"""Static security / mistake scan for an Android APK."""
import re, zipfile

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
