"""adb + APK helpers."""
import hashlib, re, shutil, subprocess, tempfile, zipfile
from pathlib import Path
from config import ANDROID_ADB

PKG_RE = re.compile(r"^[A-Za-z][\w]*(\.[A-Za-z_][\w]*)+$")
SERIAL_RE = re.compile(r"^[\w.:\-]+$")
DANGEROUS = {"CAMERA", "RECORD_AUDIO", "READ_SMS", "SEND_SMS", "RECEIVE_SMS", "READ_CONTACTS",
             "WRITE_CONTACTS", "ACCESS_FINE_LOCATION", "ACCESS_BACKGROUND_LOCATION", "READ_CALL_LOG",
             "CALL_PHONE", "READ_PHONE_STATE", "SYSTEM_ALERT_WINDOW", "REQUEST_INSTALL_PACKAGES",
             "MANAGE_EXTERNAL_STORAGE", "BIND_ACCESSIBILITY_SERVICE"}

def adb(*args, serial=None, timeout=120, binary=False):
    cmd = ["adb"]
    if serial:
        if not SERIAL_RE.match(serial):
            raise ValueError("invalid device serial")
        cmd += ["-s", serial]
    p = subprocess.run(cmd + list(args), capture_output=True, timeout=timeout)
    if p.returncode:
        raise RuntimeError((p.stderr or p.stdout).decode(errors="replace").strip())
    return p.stdout if binary else p.stdout.decode(errors="replace")

def devices():
    if ANDROID_ADB:
        try: adb("connect", ANDROID_ADB, timeout=8)
        except Exception: pass  # listed below only if it really connected
    out = []
    for line in adb("devices", "-l", timeout=15).splitlines()[1:]:
        f = line.split()
        if len(f) >= 2:
            out.append({"serial": f[0], "state": f[1], "info": " ".join(f[2:])})
    return out

def apk_files(path: Path, dest: Path):
    """Return every .apk inside a file: itself, or the members of a split bundle."""
    with zipfile.ZipFile(path) as z:
        if "AndroidManifest.xml" in z.namelist():
            return [path]
        found = []
        for i, m in enumerate(n for n in z.namelist() if n.lower().endswith(".apk")):
            target = dest / f"{i}_{Path(m).name}"      # basename only: no zip-slip
            with z.open(m) as src, open(target, "wb") as dst:
                shutil.copyfileobj(src, dst)
            found.append(target)
    if not found:
        raise ValueError("no APK found inside this file")
    return found

def analyze(path: Path):
    from androguard.core.apk import APK
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""): h.update(c)
    with tempfile.TemporaryDirectory() as td:
        files = apk_files(path, Path(td))
        apk = None
        for f in sorted(files, key=lambda x: ("base" not in x.name.lower(), -x.stat().st_size)):
            a = APK(str(f))
            if a.is_valid_APK() and a.get_package():
                apk = a; break
        if not apk:
            raise ValueError("could not parse AndroidManifest.xml")
        perms = sorted(set(apk.get_permissions()))
        try: name = apk.get_app_name()
        except Exception as e: name = f"(unreadable: {e})"
        import apk_security
        src = next(f for f in files if f.name == Path(apk.filename).name)
        ex = apk_security.extras(apk, [str(f) for f in files])
        return {"security": apk_security.scan(apk, src, files) + ex["findings"], "native_abis": ex["native_abis"],
                "trackers": ex["trackers"], "deep_links": ex["deep_links"], "app_name": name, "package": apk.get_package(),
                "version": apk.get_androidversion_name(), "version_code": apk.get_androidversion_code(),
                "min_sdk": apk.get_min_sdk_version(), "target_sdk": apk.get_target_sdk_version(),
                "main_activity": apk.get_main_activity(), "activities": apk.get_activities(),
                "permissions": perms,
                "dangerous": [p for p in perms if p.split(".")[-1] in DANGEROUS],
                "splits": len(files), "size_mb": round(path.stat().st_size / 1048576, 2),
                "sha256": h.hexdigest()}

def install(path: Path, serial):
    with tempfile.TemporaryDirectory() as td:
        files = [str(f) for f in apk_files(path, Path(td))]
        cmd = ["install"] if len(files) == 1 else ["install-multiple"]
        out = adb(*cmd, "-r", "-g", *files, serial=serial, timeout=900)
    if "Failure" in out:
        raise RuntimeError(out.strip())
    return out.strip()
