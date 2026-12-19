#!/usr/bin/env python3
"""Signs what the "store" workflow built and makes the files to upload. Works for every app.

    store-sign.py <folder with iOS.zip / macOS.zip and ent/> <out folder>

Makes the missing App Store profiles itself (kept in ~/.appstoreconnect/profiles). The certificates never leave this
Mac. It does not upload or submit.
"""
import base64, glob, json, os, plistlib, shutil, subprocess, sys, tempfile, time, uuid

KEYS = os.path.expanduser("~/.appstoreconnect"); PROFILES = f"{KEYS}/profiles"
TEAM, CERT = "QMM486NPYC", "Q43QYNG9R9"   # the Apple Distribution certificate in ios/dist.p12
PASS = open(f"{KEYS}/ios/dist.p12.pass").read().strip()
WORK = tempfile.mkdtemp()


def sh(*a, check=True, **k):
    r = subprocess.run(a, capture_output=True, text=True, stdin=subprocess.DEVNULL, **k)
    if check and r.returncode:
        sys.exit(f"failed: {a[0]} {a[1] if len(a) > 1 else ''}\n{(r.stderr or r.stdout)[-600:]}")
    return r.stdout


def keychain():
    """On macOS 13 a new keychain sometimes can't find Apple's chain, so each one is tried on a small file first."""
    for _ in range(10):
        kc, pw = f"{WORK}/{uuid.uuid4()}.keychain-db", str(uuid.uuid4())
        sh("security", "create-keychain", "-p", pw, kc); sh("security", "unlock-keychain", "-p", pw, kc); sh("security", "set-keychain-settings", kc)
        sh("security", "import", f"{KEYS}/ios/dist.p12", "-k", kc, "-P", PASS, "-T", "/usr/bin/codesign")
        sh("security", "import", f"{KEYS}/temida/installer.p12", "-k", kc, "-P", PASS, "-T", "/usr/bin/productbuild", "-T", "/usr/bin/productsign")
        sh("security", "import", f"{KEYS}/wwdr-g3.cer", "-k", kc, check=False)
        sh("security", "set-key-partition-list", "-S", "apple-tool:,apple:", "-s", "-k", pw, kc)
        sh("security", "list-keychains", "-d", "user", "-s", kc, *BEFORE)
        who = next((l.split()[1] for l in sh("security", "find-identity", "-v", "-p", "codesigning", kc).splitlines() if "Apple Distribution" in l), None)
        inst = next((l.split('"')[1] for l in sh("security", "find-identity", "-v", kc).splitlines() if "Mac Developer Installer" in l), None)
        shutil.copy("/bin/ls", f"{WORK}/try")
        if who and inst and subprocess.run(["codesign", "--force", "-s", who, f"{WORK}/try"], capture_output=True).returncode == 0:
            return kc, who, inst
        sh("security", "list-keychains", "-d", "user", "-s", *BEFORE); sh("security", "delete-keychain", kc, check=False); time.sleep(10)
    sys.exit("codesign can't use the certificate")


def read_profile(path):
    return plistlib.loads(subprocess.run(["security", "cms", "-D", "-i", path], capture_output=True).stdout)


def profile(bundle, kind, wants):
    """The store profile for this bundle id: the kept one while it still covers what the app asks for, else a new one."""
    os.makedirs(PROFILES, mode=0o700, exist_ok=True); path = f"{PROFILES}/{bundle}.{kind}.profile"
    covers = lambda p: all(k in p["Entitlements"] for k in wants if k.startswith("com.apple.developer.") or (kind == "IOS" and k == "com.apple.security.application-groups")) \
        and (kind == "MAC" or set(wants.get("com.apple.security.application-groups", [])) <= set(p["Entitlements"].get("com.apple.security.application-groups", [])))
    if os.path.exists(path) and covers(p := read_profile(path)) and p["ExpirationDate"].timestamp() > time.time() + 30 * 86400:
        return path, p
    ids = json.loads(sh("asc", "bundle-ids", "list", "--paginate", "--output", "json"))["data"]
    rid = next((d["id"] for d in ids if d["attributes"]["identifier"] == bundle), None) or sys.exit(f"{bundle} is not registered with Apple")
    made = json.loads(sh("asc", "profiles", "create", "--name", f"{bundle} {kind.lower()} store {time.strftime('%Y-%m-%d %H%M')}",
                         "--profile-type", "IOS_APP_STORE" if kind == "IOS" else "MAC_APP_STORE", "--bundle", rid, "--certificate", CERT, "--output", "json"))
    open(path, "wb").write(base64.b64decode(made["data"]["attributes"]["profileContent"])); p = read_profile(path)
    if not covers(p):
        sys.exit(f"{bundle}: Apple's profile lacks something the app asks for.\nasks: {sorted(wants)}\nhas: {sorted(p['Entitlements'])}\nTurn it on with asc bundle-ids capabilities.")
    return path, p


def expand(v, bundle):
    if isinstance(v, str):
        return v.replace("$(AppIdentifierPrefix)", TEAM + ".").replace("$(TeamIdentifierPrefix)", TEAM + ".").replace("$(CFBundleIdentifier)", bundle).replace("$(PRODUCT_BUNDLE_IDENTIFIER)", bundle)
    if isinstance(v, list):
        return [expand(x, bundle) for x in v]
    return {k: expand(x, bundle) for k, x in v.items()} if isinstance(v, dict) else v


def sign(path, kind, version, build):
    """One app or extension, after everything inside it."""
    root = f"{path}/Contents" if kind == "MAC" else path
    for sub in sorted(glob.glob(f"{root}/PlugIns/*.appex") + glob.glob(f"{root}/Extensions/*.appex") + glob.glob(f"{root}/Watch/*.app")):
        sign(sub, kind, version, build)
    for lib in sorted(glob.glob(f"{root}/Frameworks/*")):
        sh("codesign", "--force", "--timestamp", "-s", WHO, lib)
    info_path = f"{root}/Info.plist"; info = plistlib.load(open(info_path, "rb")); bundle = info["CFBundleIdentifier"]
    if (info["CFBundleVersion"], info["CFBundleShortVersionString"]) != (build, version):
        info["CFBundleVersion"], info["CFBundleShortVersionString"] = build, version   # the store wants every part to match the app
        plistlib.dump(info, open(info_path, "wb"), fmt=plistlib.FMT_BINARY)
    asks = f"{IN}/ent/{bundle}.{kind}.plist"
    wants = expand(plistlib.load(open(asks, "rb")), bundle) if os.path.exists(asks) else {}
    for k in ("application-identifier", "com.apple.application-identifier", "get-task-allow", "com.apple.security.get-task-allow"):
        wants.pop(k, None)
    where, p = profile(bundle, kind, wants)
    shutil.copy(where, f"{root}/{'embedded.provisionprofile' if kind == 'MAC' else 'embedded.mobileprovision'}")
    wants["com.apple.application-identifier" if kind == "MAC" else "application-identifier"] = f"{TEAM}.{bundle}"
    wants["com.apple.developer.team-identifier"] = TEAM
    if kind == "IOS" and p["Entitlements"].get("beta-reports-active"):
        wants["beta-reports-active"] = True
    ent = f"{WORK}/{bundle}.{kind}.plist"; plistlib.dump(wants, open(ent, "wb"))
    sh("xattr", "-cr", path); sh("chmod", "-R", "a+rX", path)
    sh("codesign", "--force", "--timestamp", *(["--options", "runtime"] if kind == "MAC" else []), "--entitlements", ent, "-s", WHO, path)
    print(f"  signed {bundle}: {', '.join(sorted(k.split('.')[-1] for k in wants))}")


IN, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); os.makedirs(OUT, exist_ok=True)
BEFORE = [l.strip().strip('"') for l in sh("security", "list-keychains", "-d", "user").splitlines()]
KC = None
try:
    KC, WHO, INST = keychain()
    for platform, kind in (("iOS", "IOS"), ("macOS", "MAC")):
        if not os.path.exists(f"{IN}/{platform}.zip"):
            continue
        box = f"{WORK}/{platform}"; sh("ditto", "-x", "-k", f"{IN}/{platform}.zip", box)
        app = glob.glob(f"{box}/Payload/*.app")[0]; info = plistlib.load(open(app + ("/Contents" if kind == "MAC" else "") + "/Info.plist", "rb"))
        version, build = info["CFBundleShortVersionString"], info["CFBundleVersion"]; name = os.path.basename(app)[:-4].replace(" ", "")
        print(f"{platform}: {name} {version} ({build}), {info.get('DTXcode')}, icon {info.get('CFBundleIconName')}")
        sign(app, kind, version, build); sh("codesign", "--verify", "--strict", "--deep", app)
        if kind == "IOS":
            f = f"{OUT}/{name}-{version}.ipa"; os.path.exists(f) and os.remove(f); sh("zip", "-qry", f, *os.listdir(box), cwd=box)
        else:
            if "arm64" not in (a := sh("lipo", "-archs", f"{app}/Contents/MacOS/{info['CFBundleExecutable']}")) or "x86_64" not in a:
                sys.exit(f"not a universal build: {a}")
            f = f"{OUT}/{name}-{version}.pkg"; sh("productbuild", "--component", app, "/Applications", "--sign", INST, "--keychain", KC, f)
            sh("pkgutil", "--check-signature", f)
        print("ready:", f, f"{os.path.getsize(f) / 1e6:.1f} MB")
finally:
    sh("security", "list-keychains", "-d", "user", "-s", *BEFORE)
    if KC:
        sh("security", "delete-keychain", KC, check=False)
    shutil.rmtree(WORK, ignore_errors=True)
