import sys, zipfile, pathlib, re, json
apk=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2])
badging=(out/'badging.txt').read_text()
manifest=(out/'manifest.txt').read_text()
with zipfile.ZipFile(apk) as z:
    names=z.namelist()
    abis=sorted({n.split('/')[1] for n in names if n.startswith('lib/') and n.endswith('.so')})
    dex=[z.read(n) for n in names if re.fullmatch(r'classes\d*\.dex',n)]
    markers={s:sum(d.count(s.encode()) for d in dex) for s in ['io/sentry/','sentry.io','edge-dns.pwhs.app']}
checks={'package': "package: name='app.luma.shield'" in badging,'arm64_only':abis==['arm64-v8a'],'no_sentry_native':not any('sentry' in n.lower() for n in names),'no_sentry_dex_namespace':markers['io/sentry/']==0,'vpn_service_permission':'android.permission.BIND_VPN_SERVICE' in manifest,'backup_disabled':bool(re.search(r'android:allowBackup[^\n]*0x0(?:\s|$)',manifest))}
report={'apk_bytes':apk.stat().st_size,'abis':abis,'checks':checks,'endpoint_markers_review_only':markers,'limitations':'Static checks only; no runtime or feature validation.'}
(out/'binary-audit.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
sys.exit(not all(checks.values()))
