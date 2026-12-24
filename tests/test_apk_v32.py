"""Unit tests for the v3.2 APK checks. Run: python3 tests/test_apk_v32.py (needs androguard only for the last test)."""
import os, struct, sys, tempfile, zipfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "api"))
import apk_security as s

def elf64(align, ph=1):
    h = bytearray(64); h[:4] = b"\x7fELF"; h[4] = 2; h[5] = 1
    struct.pack_into("<Q", h, 32, 64); struct.pack_into("<HH", h, 54, 56, ph)
    p = bytearray(56 * ph)
    for i in range(ph):
        struct.pack_into("<I", p, i * 56, 1); struct.pack_into("<Q", p, i * 56 + 48, align)
    return bytes(h + p)

def make(files, stored=True, pad=False):
    f = tempfile.NamedTemporaryFile(suffix=".apk", delete=False); f.close()
    with zipfile.ZipFile(f.name, "w") as z:
        if pad: z.writestr("pad.txt", b"x" * 100)       # shifts offsets so stored data is unaligned
        for n, d in files.items():
            z.writestr(zipfile.ZipInfo(n), d, compress_type=zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED)
    return f.name

def titles(p): return [x["title"] for x in s.native_checks([p])[1]]
ok = fail = 0
def check(name, cond):
    global ok, fail
    print(("PASS " if cond else "FAIL ") + name); ok += cond; fail += not cond

check("elf 4k align detected", s.elf_min_load_align(elf64(4096)) == 4096)
check("elf 16k align detected", s.elf_min_load_align(elf64(16384)) == 16384)
check("min over several LOAD headers", s.elf_min_load_align(elf64(65536, ph=3)) == 65536)
check("non-ELF returns None", s.elf_min_load_align(b"hello" * 40) is None)
check("truncated ELF returns None", s.elf_min_load_align(elf64(4096)[:70]) is None)
p = make({"lib/arm64-v8a/liba.so": elf64(4096)}, stored=False)
check("4k ELF flagged (compressed lib)", any("not 16 KB aligned: lib/arm64-v8a/liba.so" in t for t in titles(p)))
p = make({"lib/arm64-v8a/liba.so": elf64(16384)}, stored=False)
check("16k ELF compressed: no finding", titles(p) == [])
p = make({"lib/armeabi-v7a/libb.so": elf64(4096)})
check("32-bit only flagged high", any(x["severity"] == "high" and "32-bit" in x["title"] for x in s.native_checks([p])[1]))
check("32-bit ABI libs are not judged for 16 KB", not any("16 KB" in t for t in titles(p)))
p = make({"lib/arm64-v8a/libc.so": elf64(16384)}, stored=True, pad=True)
check("stored lib at unaligned zip offset flagged", any("inside the zip" in t for t in titles(p)))
p = make({"classes.dex": b"..Lcom/appsflyer/AppsFlyerLib;..Lcom/google/firebase/analytics/FirebaseAnalytics;.."})
check("tracker signatures found", s.tracker_hits([p]) == ["AppsFlyer", "Google Analytics / Firebase Analytics"])
p = make({"classes.dex": b"nothing here"})
check("no false tracker hit", s.tracker_hits([p]) == [])

# ---- manifest-driven checks use fake APK objects (real binary XML is covered by the real-APK test) ----
from lxml import etree
A = 'xmlns:android="http://schemas.android.com/apk/res/android"'
class Fake:
    def __init__(self, manifest): self.m = etree.fromstring(manifest)
    def get_android_manifest_xml(self): return self.m
man = f"""<manifest {A}><application android:networkSecurityConfig="@xml/nsc">
<activity android:name=".M"><intent-filter android:autoVerify="true"><action android:name="android.intent.action.VIEW"/>
<data android:scheme="https" android:host="a.example"/></intent-filter>
<intent-filter><action android:name="android.intent.action.VIEW"/><data android:scheme="http" android:host="b.example"/><data android:scheme="myapp"/></intent-filter>
</activity></application></manifest>"""
f = Fake(man)
dl = {l["url"]: l["auto_verify"] for l in s.deep_links(f)}
check("deep links listed with autoVerify flag", dl == {"https://a.example": True, "http://b.example": False, "myapp://*": False})
orig = s.axml_attrs
s.axml_attrs = lambda apk, n: etree.fromstring('<network-security-config><base-config cleartextTrafficPermitted="true"><trust-anchors><certificates src="user"/></trust-anchors></base-config></network-security-config>')
t1 = [x["title"] for x in s.network_config_findings(f)]
check("cleartext in network config flagged", any("cleartext" in x for x in t1))
check("user CA trust flagged", any("user-installed" in x for x in t1))
s.axml_attrs = lambda apk, n: etree.fromstring('<network-security-config><base-config cleartextTrafficPermitted="false"/></network-security-config>')
check("strict network config: no finding", s.network_config_findings(f) == [])
s.axml_attrs = lambda apk, n: None
check("unreadable config reported, not crashed", len(s.network_config_findings(f)) == 1)
s.axml_attrs = orig
check("no networkSecurityConfig attr: nothing", s.network_config_findings(Fake(f"<manifest {A}><application/></manifest>")) == [])
r = s.extras(f, [make({"classes.dex": b"x"})])
check("extras flags http deep link and missing autoVerify", any("plain http" in x["title"] for x in r["findings"]) and any("without autoVerify" in x["title"] for x in r["findings"]))
try:
    from loguru import logger; logger.remove()
    from androguard.core.apk import APK
    root = os.getenv("TEST_APK")
    if root:
        a = APK(root); r = s.extras(a, [root])
        check("extras on real APK returns structure", set(r) == {"findings", "native_abis", "trackers", "deep_links"})
        print("   ", r["native_abis"], r["trackers"], r["deep_links"][:3], [f["title"] for f in r["findings"]])
except ImportError:
    print("SKIP real-APK test (androguard not installed)")
print(f"{ok} passed, {fail} failed"); sys.exit(1 if fail else 0)
