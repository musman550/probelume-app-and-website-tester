"""Static security / mistake scan for an Android APK."""
import re, struct, zipfile

SECRETS = {
    "Google API key": rb"AIza[0-9A-Za-z_\-]{35}",
    "AWS access key": rb"AKIA[0-9A-Z]{16}",
    "Private key block": rb"-----BEGIN (?:RSA |EC )?PRIVATE KEY-----",
    "GitHub token": rb"ghp_[0-9A-Za-z]{36}",
    "Stripe live key": rb"sk_live_[0-9A-Za-z]{20,}",
}
NS = "{http://schemas.android.com/apk/res/android}"

def scan(apk, path, extra=()):
    out = []
    def add(sev, title, fix): out.append({"severity": sev, "title": title, "fix": fix})
    m = apk.get_android_manifest_xml()
    app = m.find("application") if m is not None else None
    get = lambda k: app.get(NS + k) if app is not None else None
    if get("debuggable") == "true": add("critical", "App is debuggable", "Ship a release build with debuggable=false")
    if get("usesCleartextTraffic") == "true": add("high", "Cleartext HTTP traffic is allowed", "Set usesCleartextTraffic=false and use HTTPS")
    if get("allowBackup") != "false": add("medium", "allowBackup is not disabled", "Set allowBackup=false or define backup rules")
    if app is not None:
        for kind in ("activity", "service", "receiver", "provider"):
            for c in app.findall(kind):
                launcher = any(x.get(NS + "name") == "android.intent.category.LAUNCHER" for x in c.iter("category"))
                if c.get(NS + "exported") == "true" and not c.get(NS + "permission") and not launcher:
                    add("medium", f"Exported {kind} without permission: {c.get(NS + 'name')}", "Set exported=false or protect it with a permission")
    t = apk.get_target_sdk_version()
    if t and int(t) < 35: add("medium", f"targetSdk {t} is old", "Raise targetSdk; Google Play enforces a recent level")
    for one in dict.fromkeys([path, *extra]):   # base + every split
      with zipfile.ZipFile(one) as z:
        for n in z.namelist():
            if not (n.endswith((".dex", ".json", ".xml", ".properties", ".js"))): continue
            data = z.read(n)
            for label, rx in SECRETS.items():
                for hit in set(re.findall(rx, data)):
                    s = hit.decode(errors="replace")
                    add("high", f"Possible {label} in {n}: {s[:6]}...", "Revoke the key and move it server-side")
    return out


# ---------------- v3.2 extras: native libs, trackers, network config, deep links ----------------
# Class-path prefixes of well-known analytics / ads SDKs. This is a short signature list, not the full Exodus database.
TRACKERS = {
    "Google Analytics / Firebase Analytics": b"Lcom/google/firebase/analytics/",
    "Google AdMob / Ads": b"Lcom/google/android/gms/ads/",
    "Facebook SDK / Audience Network": b"Lcom/facebook/ads/",
    "AppsFlyer": b"Lcom/appsflyer/",
    "Adjust": b"Lcom/adjust/sdk/",
    "Branch": b"Lio/branch/",
    "Mixpanel": b"Lcom/mixpanel/android/",
    "Flurry": b"Lcom/flurry/",
    "OneSignal": b"Lcom/onesignal/",
    "AppLovin": b"Lcom/applovin/",
    "Unity Ads": b"Lcom/unity3d/ads/",
    "Segment": b"Lcom/segment/analytics/",
    "Amplitude": b"Lcom/amplitude/",
}
PAGE = 16384
ABI64 = ("arm64-v8a", "x86_64")

def elf_min_load_align(data):
    """Smallest p_align over PT_LOAD segments of an ELF file, or None if it is not a readable ELF."""
    if len(data) < 64 or data[:4] != b"\x7fELF": return None
    is64, le = data[4] == 2, data[5] == 1
    e = "<" if le else ">"
    try:
        if is64: phoff, phentsize, phnum = struct.unpack_from(e + "Q", data, 32)[0], *struct.unpack_from(e + "HH", data, 54)
        else:    phoff, phentsize, phnum = struct.unpack_from(e + "I", data, 28)[0], *struct.unpack_from(e + "HH", data, 42)
        aligns = []
        for i in range(phnum):
            o = phoff + i * phentsize
            if struct.unpack_from(e + "I", data, o)[0] != 1: continue          # PT_LOAD
            aligns.append(struct.unpack_from(e + ("Q" if is64 else "I"), data, o + (48 if is64 else 28))[0])
        return min(aligns) if aligns else None
    except struct.error:
        return None

def native_checks(zip_paths):
    """Return (abis, findings) for lib/<abi>/*.so across base + split APKs."""
    out, abis, bad_elf, bad_zip = [], set(), [], []
    for one in zip_paths:
        with zipfile.ZipFile(one) as z, open(one, "rb") as raw:
            for i in z.infolist():
                m = re.match(r"lib/([^/]+)/[^/]+\.so$", i.filename)
                if not m: continue
                abi = m.group(1); abis.add(abi)
                if abi not in ABI64: continue
                if i.compress_type == zipfile.ZIP_STORED:
                    raw.seek(i.header_offset + 26)
                    nl, el = struct.unpack("<HH", raw.read(4))
                    if (i.header_offset + 30 + nl + el) % PAGE: bad_zip.append(i.filename)
                al = elf_min_load_align(z.read(i))
                if al is not None and al < PAGE: bad_elf.append(f"{i.filename} (p_align {al})")
    def add(sev, title, fix): out.append({"severity": sev, "title": title, "fix": fix})
    if abis and not (abis & set(ABI64)) and "armeabi-v7a" in abis:
        add("high", "Only 32-bit native libraries (no arm64-v8a)", "Ship arm64-v8a libraries: Google Play requires 64-bit support")
    if bad_elf:
        add("medium", f"{len(bad_elf)} native libs not 16 KB aligned: " + ", ".join(bad_elf[:4]),
            "Rebuild with NDK r28+ (or add -Wl,-z,max-page-size=16384). Google's page-size guide (checked Dec 2026) says Play will block updates that do not support 16 KB pages from 1 Feb 2027 for apps targeting Android 15+")
    if bad_zip:
        add("medium", f"{len(bad_zip)} uncompressed native libs are not 16 KB aligned inside the zip: " + ", ".join(bad_zip[:3]),
            "Rebuild with AGP 8.5.1+ or run zipalign -P 16")
    return abis, out

def tracker_hits(zip_paths):
    found = set()
    for one in zip_paths:
        with zipfile.ZipFile(one) as z:
            for n in z.namelist():
                if not n.endswith(".dex"): continue
                data = z.read(n)
                found |= {name for name, sig in TRACKERS.items() if sig in data}
    return sorted(found)

def axml_attrs(apk, name):
    """Parse a binary XML resource in the APK; returns the lxml root or None."""
    try:
        from androguard.core.axml import AXMLPrinter
        return AXMLPrinter(apk.get_file(name)).get_xml_obj()
    except Exception:
        return None

def network_config_findings(apk):
    out = []
    m = apk.get_android_manifest_xml()
    app = m.find("application") if m is not None else None
    ref = app.get(NS + "networkSecurityConfig") if app is not None else None
    if not ref: return out
    root = None
    for cand in ("res/xml/network_security_config.xml",):
        root = axml_attrs(apk, cand)
    if root is None:
        out.append({"severity": "low", "title": "networkSecurityConfig is set but could not be read", "fix": "Check res/xml/network_security_config.xml by hand"})
        return out
    if any(d.get("cleartextTrafficPermitted") == "true" for d in root.iter() if d.tag in ("base-config", "domain-config")):
        out.append({"severity": "high", "title": "network_security_config permits cleartext HTTP", "fix": "Set cleartextTrafficPermitted=false except for hosts you must keep on HTTP"})
    for c in root.iter("certificates"):
        if c.get("src") == "user":
            out.append({"severity": "medium", "title": "network_security_config trusts user-installed CAs", "fix": "Remove src=\"user\" outside debug-overrides"}); break
    return out

def deep_links(apk):
    """List scheme://host intent-filters and whether autoVerify is on (the assetlinks.json check needs the network, so it is not done here)."""
    m = apk.get_android_manifest_xml()
    links = []
    if m is None: return links
    for f in m.iter("intent-filter"):
        if not any(a.get(NS + "name") == "android.intent.action.VIEW" for a in f.findall("action")): continue
        for d in f.findall("data"):
            sch, host = d.get(NS + "scheme"), d.get(NS + "host")
            if sch and sch not in ("content", "file"):
                links.append({"url": f"{sch}://{host or '*'}", "auto_verify": f.get(NS + "autoVerify") == "true"})
    return [dict(t) for t in {tuple(sorted(l.items())) for l in links}]

def extras(apk, zip_paths):
    abis, findings = native_checks(zip_paths)
    findings += network_config_findings(apk)
    links = deep_links(apk)
    web = [l for l in links if l["url"].startswith(("http://", "https://")) and not l["auto_verify"]]
    if web: findings.append({"severity": "low", "title": f"{len(web)} web deep links without autoVerify", "fix": "Add android:autoVerify=\"true\" and publish /.well-known/assetlinks.json so links open the app without a chooser"})
    if any(l["url"].startswith("http://") for l in links):
        findings.append({"severity": "medium", "title": "Deep link accepts plain http://", "fix": "Use https:// app links"})
    return {"findings": findings, "native_abis": sorted(abis), "trackers": tracker_hits(zip_paths), "deep_links": sorted(links, key=lambda l: l["url"])}
