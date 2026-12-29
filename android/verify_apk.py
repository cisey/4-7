import pathlib, subprocess, sys, zipfile, os
apk=pathlib.Path(sys.argv[1])
with zipfile.ZipFile(apk) as z:
    files=set(z.namelist())
    expected=["index.html","app.mjs","model.mjs","style.css","manifest.webmanifest","icons/icon-192.png","icons/icon-512.png","icons/maskable-512.png"]
    assert {p for p in files if p.startswith("assets/") and not p.endswith("/")}=={"assets/"+p for p in expected}
    for p in expected: assert z.read("assets/"+p)==pathlib.Path(p).read_bytes(),p
    assert "classes.dex" in files and not any(p.startswith("lib/") for p in files)
sdk=os.environ.get("ANDROID_HOME") or os.environ["ANDROID_SDK_ROOT"]
aapt=pathlib.Path(sdk)/"build-tools/35.0.0/aapt"
permissions=subprocess.check_output([aapt,"dump","permissions",apk],text=True)
assert "uses-permission" not in permissions, permissions
assert apk.stat().st_size<1_000_000,apk.stat().st_size
print("PASS exact 8 shared assets, one Java dex, no native libraries, zero permissions, APK under 1 MB")
