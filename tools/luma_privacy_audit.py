#!/usr/bin/env python3
"""Source-level guardrails for the experimental Luma Shield branch.

This is not a runtime proof of no network egress. The original VPN/Go stack still
needs an explicit outbound-connect audit and independent Android packet capture.
"""
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[1]
def load(path): return (root / path).read_text(encoding="utf-8")
checks=[]
def check(name, passed):
    checks.append((name,bool(passed)))
    print(("[PASS] " if passed else "[FAIL] ") + name)

build=load("app/build.gradle.kts")
manifest=load("app/src/main/AndroidManifest.xml")
prefs=load("app/src/main/java/app/pwhs/blockads/data/datastore/prefs/VpnSecurityPreferences.kt")
filters=load("app/src/main/java/app/pwhs/blockads/data/datastore/prefs/FilterPreferences.kt")
http=load("app/src/main/java/app/pwhs/blockads/data/logging/HttpDebugLogStore.kt")
logger=load("app/src/main/java/app/pwhs/blockads/utils/FileLoggingTree.kt")
startup=load("app/src/main/java/app/pwhs/blockads/BlockAdsApplication.kt")
locales=load("app/src/main/res/xml/locales_config.xml")
labels=load("app/src/main/res/values/strings.xml")

check("Separate app package", 'applicationId = "app.luma.shield"' in build)
check("ARM64 build only", 'include("arm64-v8a")' in build)
check("No Sentry runtime dependency or plugin", "libs.sentry.android" not in build and "libs.plugins.sentry" not in build)
check("No Sentry endpoint in manifest", "io.sentry" not in manifest)
check("Android backup disabled", 'android:allowBackup="false"' in manifest)
check("Automation receiver not externally callable", bool(re.search(r'<receiver\s+android:name="\.receiver\.TaskerReceiver"\s+android:exported="false"', manifest)))
check("No telemetry implementation", "io.sentry" not in load("app/src/main/java/app/pwhs/blockads/utils/CrashReportingManager.kt"))
check("DNS logging disabled by default", "prefs[KEY_RECORD_DNS_LOGS] ?: false" in prefs)
check("Diagnostic logging disabled by default", "prefs[KEY_DIAGNOSTIC_LOGGING_ENABLED] ?: false" in prefs)
check("HTTP request logging disabled by default", "sp.getBoolean(KEY_RECORDING, false)" in http)
check("File logs disabled by default", "getBoolean(PREF_ENABLED, false)" in logger)
check("Remote filter and GeoIP updates disabled by default",
      "prefs[KEY_AUTO_UPDATE_ENABLED] ?: false" in filters and "prefs[KEY_GEOIP_AUTO_UPDATE] ?: false" in filters)
check("No initial remote update worker scheduling",
      all(x not in startup for x in ["FilterUpdateScheduler.scheduleFilterUpdate", "ConfigUpdateScheduler.scheduleConfigUpdate",
                                  "BrowserRuleUpdateWorker.schedule", "GeoIpUpdateWorker.schedule"]))
check("English only locale manifest", re.findall(r'android:name="([^"]+)"', locales) == ["en"])
locale_dirs=[p for p in (root / "app/src/main/res").glob("values-*") if p.is_dir() and p.name!="values-night"]
check("No extra phone translations", not locale_dirs)
check("Luma Shield label", '>Luma Shield</string>' in labels)

import xml.etree.ElementTree as ET
required_domains = ["root","file","database","sharedpref","external","device_root","device_file","device_database","device_sharedpref"]
legacy = ET.fromstring(load("app/src/main/res/xml/backup_rules.xml"))
modern = ET.fromstring(load("app/src/main/res/xml/data_extraction_rules.xml"))
def excludes_all(node):
    return node is not None and all(any(e.get("domain")==d and e.get("path")=="." for e in node.findall("exclude")) for d in required_domains)
check("Legacy backup excludes all app data", excludes_all(legacy))
check("Cloud backup and device transfer exclude all app data", excludes_all(modern.find("cloud-backup")) and excludes_all(modern.find("device-transfer")))

failed=sum(not ok for _,ok in checks)
print(f"\n{len(checks)-failed}/{len(checks)} source-level checks passed.")
print("IMPORTANT: PASS does not establish zero external connections or APK source reproducibility.")
sys.exit(bool(failed))
