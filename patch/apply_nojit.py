#!/usr/bin/env python3
"""PCL-iOS: turn upstream PojavLauncher_iOS into a no-JIT build.

Goal: never require a debugger / JIT entitlement, never gate the UI on JIT,
never exit because JIT is missing, and force the JVM interpreter (-Xint)
when JIT is unavailable.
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

# 3. Never block the launcher UI on a JIT wait dialog.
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

# 4. Remove the startup JIT gate entirely: no "JIT not supported" alert,
#    no exit(-1). This was what killed the app when the alert was dismissed.
menu = root / "Natives/LauncherMenuViewController.m"
ms = menu.read_text(encoding="utf-8")
start_marker = '    if (getEntitlementValue(@"get-task-allow")) {'
end_marker = '[self presentViewController:alert animated:YES completion:nil];'
new_block = (
    '    // PCL-iOS: JIT is optional. Never show a warning alert, never exit.\n'
    '    if (isJITEnabled(false)) {\n'
    '        NSLog(@"[PCL-iOS] JIT already enabled");\n'
    '    } else {\n'
    '        NSLog(@"[PCL-iOS] No JIT available, running in interpreter mode (-Xint)");\n'
    '    }\n'
)
if new_block in ms:
    print("[skip] LauncherMenuViewController.m already patched")
elif start_marker in ms and end_marker in ms:
    start = ms.find(start_marker)
    e = ms.find(end_marker, start)
    close = ms.find("\n    }\n", e)
    if e < 0 or close < 0:
        raise SystemExit("[fail] cannot delimit JIT gate block")
    end = close + len("\n    }\n")
    menu.write_text(ms[:start] + new_block + ms[end:], encoding="utf-8")
    print("[ok]   LauncherMenuViewController.m (JIT gate removed)")
else:
    raise SystemExit("[fail] JIT gate block not found")

# 5. Show up as PCL on the home screen.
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

# 6. Drop java-21 from the build: upstream nightly.link JRE artifacts are dead,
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
