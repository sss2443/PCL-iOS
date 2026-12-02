#!/usr/bin/env python3
"""PCL-iOS: turn upstream PojavLauncher_iOS into a no-JIT build.

Goal: never require a debugger / JIT entitlement, always able to launch,
and force the JVM interpreter (-Xint) when JIT is unavailable.
"""
import pathlib
import sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "src")


def patch(rel, old, new):
    p = root / rel
    if not p.is_file():
        raise SystemExit(f"[fail] missing file: {rel}")
    s = p.read_text(encoding="utf-8")
    if old not in s:
        if new in s:
            print(f"[skip] {rel} already patched")
            return
        raise SystemExit(f"[fail] anchor not found in {rel}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")
    print(f"[ok]   {rel}")


# 1. Force interpreter mode when JIT is not available.
patch(
    "Natives/JavaLauncher.m",
    '    margv[++margc] = "-XstartOnFirstThread";\n',
    '    margv[++margc] = "-XstartOnFirstThread";\n'
    '    // PCL-iOS: no JIT -> interpreter only, avoids W^X denial crashes\n'
    '    if (!isJITEnabled(false)) {\n'
    '        margv[++margc] = "-Xint";\n'
    '        NSLog(@"[PCL-iOS] JIT unavailable, launching in interpreter mode (-Xint)");\n'
    '    }\n',
)

# 2. Default the "skip waiting for JIT" switch to ON.
patch(
    "Natives/PLPreferences.m",
    '            @"debug_skip_wait_jit": @NO,',
    '            @"debug_skip_wait_jit": @YES,',
)

# 3. Never block the UI on a JIT wait dialog.
patch(
    "Natives/LauncherNavigationController.m",
    '    localVersionList = remoteVersionList = nil;\n'
    '    BOOL hasTrollStoreJIT = getEntitlementValue(@"com.apple.private.local.sandboxed-jit");\n',
    '    localVersionList = remoteVersionList = nil;\n'
    '    // PCL-iOS: this build is designed to run without JIT, never block on it\n'
    '    if (getPrefBool(@"debug.debug_skip_wait_jit")) {\n'
    '        [ALTServerManager.sharedManager stopDiscovering];\n'
    '        handler();\n'
    '        return;\n'
    '    }\n'
    '    BOOL hasTrollStoreJIT = getEntitlementValue(@"com.apple.private.local.sandboxed-jit");\n',
)

# 4. Show up as PCL on the home screen.
patch(
    "Natives/Info.plist",
    '\t<key>CFBundleDisplayName</key>\n\t<string>PojavLauncher</string>',
    '\t<key>CFBundleDisplayName</key>\n\t<string>PCL</string>',
)
patch(
    "Natives/Info.plist",
    '\t<key>CFBundleName</key>\n\t<string>PojavLauncher</string>',
    '\t<key>CFBundleName</key>\n\t<string>PCL</string>',
)


# 5. Drop java-21 from the build: upstream nightly.link JRE artifacts are dead,
#    PCL-iOS ships Java 8/17 extracted from the official v2.2 IPA instead.
mk = root / "Makefile"
lines = mk.read_text(encoding="utf-8").splitlines(keepends=True)
keep = []
dropped = 0
for ln in lines:
    if ("METHOD_JAVA_UNPACK,21" in ln or "JRE21_DIR" in ln
            or "java-21-openjdk" in ln or "jre21-ios-aarch64" in ln):
        dropped += 1
        continue
    keep.append(ln)
if dropped:
    mk.write_text("".join(keep), encoding="utf-8")
    print(f"[ok]   Makefile (dropped {dropped} java-21 lines)")
else:
    print("[skip] Makefile already patched")

print("[done] no-JIT patch applied")
