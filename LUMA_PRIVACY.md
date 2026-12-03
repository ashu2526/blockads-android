# Luma Shield — experimental privacy fork

Based on BlockAds Android, licensed GPL-3.0. Upstream copyright and license retained.

## Intended product
* Android phone, ARM64, English-only build
* DNS ad/tracker blocking without mandatory accounts
* No Sentry crash analytics SDK
* No automatic remote filter/config/GeoIP requests at startup
* DNS/HTTP/diagnostic logs off by default
* Android cloud/device backup disabled
* Separate package: `app.luma.shield`

## Current status (v0.1 development)
**EXPERIMENTAL. NOT YET PRIVACY-CERTIFIED.**

These changes reduce risk but do not yet implement a hard application-owned
network egress firewall. The original Kotlin and Go engine still contain
features able to contact external sites (such as manually initiated DNS tests,
proxy functions or network requests). They require a complete audit and either
removal or explicit destination allowlisting.

Do not enable HTTPS interception or install its CA certificate on a daily-driver
device. Users should not install the experimental APK for banking-sensitive use
until runtime tests are completed.

## Building
The `Luma Shield - Android privacy build` GitHub Actions workflow uses a
source-built Go tunnel and makes a debug-signed ARM64 APK available as a run
artifact. A second optimized, R8-minified ARM64 APK uses temporary debug signing.
Neither APK uses a permanent production signing key; updating across cloud
runners might require uninstalling a previous experimental installation.

## Verification
`python3 tools/luma_privacy_audit.py` checks selected source-level privacy
guardrails. It **does not** validate runtime network connections, supplied
dependencies, or build reproducibility. Planned next tests are (1) Kotlin and
Go outbound network allowlist, (2) offline rule-loading, (3) packet capture
on an independent gateway, (4) signed release provenance and malware scan.

## Licensing
This fork preserves the GNU GPL v3.0 terms. Source and corresponding notices
must accompany distributions as required by GPL-3.0.

## Full-feature policy
Preserve system-wide VPN filtering, DNS, firewall, HTTPS and cosmetic filtering, embedded browser, proxies, root mode, widgets and optional local logs. HTTPS remains opt-in; do not install the CA until independent security validation. Automatic updates require a future explicit approved-source policy; currently startup downloads remain disabled. Size optimization must not remove filtering capabilities. Backup rules explicitly exclude all app data from cloud backup and device transfer, including the CA private key.
