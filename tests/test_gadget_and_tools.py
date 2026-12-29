"""Gadget 插桩与权限/工具辅助模块单元测试（无需真机）。"""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from island.core import device as dev
from island.core import gadget as g


class TestSmaliInjection(unittest.TestCase):
    def test_inject_into_existing_clinit_bumps_locals(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "MainActivity.smali"
            p.write_text(
                ".class public Lcom/demo/MainActivity;\n"
                ".super Landroid/app/Activity;\n\n"
                ".method static constructor <clinit>()V\n"
                "    .locals 2\n\n"
                "    const-string v0, \"abc\"\n"
                "    return-void\n"
                ".end method\n",
                encoding="utf-8",
            )
            mode = g.inject_load_library_into_smali(p)
            self.assertEqual(mode, "clinit")
            out = p.read_text(encoding="utf-8")
            self.assertIn(".locals 3", out)
            self.assertIn('const-string v2, "frida-gadget"', out)
            self.assertIn("Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V", out)
            self.assertIn('const-string v0, "abc"', out)

    def test_inject_new_clinit_when_missing_and_idempotent(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "MyApp.smali"
            p.write_text(
                ".class public Lcom/demo/MyApp;\n"
                ".super Landroid/app/Application;\n\n"
                ".method public constructor <init>()V\n"
                "    .locals 0\n"
                "    return-void\n"
                ".end method\n",
                encoding="utf-8",
            )
            mode1 = g.inject_load_library_into_smali(p)
            self.assertEqual(mode1, "new_clinit")
            mode2 = g.inject_load_library_into_smali(p)
            self.assertEqual(mode2, "already_injected")
            out = p.read_text(encoding="utf-8")
            self.assertEqual(out.count('loadLibrary(Ljava/lang/String;)V'), 1)
            self.assertIn("<init>()V", out)


class TestManifestParsing(unittest.TestCase):
    def test_parse_text_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            wd = Path(d)
            (wd / "AndroidManifest.xml").write_text(
                '<?xml version="1.0" encoding="utf-8"?>'
                '<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="com.demo.app">'
                '<application android:name=".MyApp" android:extractNativeLibs="false">'
                '<activity android:name=".MainActivity" android:exported="true">'
                '<intent-filter>'
                '<action android:name="android.intent.action.MAIN" />'
                '<category android:name="android.intent.category.LAUNCHER" />'
                '</intent-filter></activity></application></manifest>',
                encoding="utf-8",
            )
            pkg, app_name, launchers, attrs = g.parse_manifest_info(wd)
            self.assertEqual(pkg, "com.demo.app")
            self.assertEqual(app_name, ".MyApp")
            self.assertEqual(launchers[0], ".MainActivity")
            self.assertEqual(attrs.get("extractNativeLibs"), "false")
            self.assertEqual(g._full_class_name(pkg, app_name), "com.demo.app.MyApp")

            changed = g.ensure_extract_native_libs(wd)
            self.assertTrue(changed)
            _, _, _, attrs2 = g.parse_manifest_info(wd)
            self.assertEqual(attrs2.get("extractNativeLibs"), "true")


class TestPermissionManager(unittest.TestCase):
    def test_grant_and_revoke_flow(self):
        granted = set()

        def fake_adb(args, serial=None, timeout=8):
            # args: ["shell", "pm", "grant"/"revoke", pkg, perm] 或 dumpsys
            if "dumpsys" in args:
                lines = [f"      {p}: granted=true" for p in granted]
                return ("\n".join(lines) + "\n").encode()
            if "pm" in args and "grant" in args:
                idx = args.index("grant")
                if idx + 2 < len(args):
                    granted.add(args[idx + 2])
                return b""
            if "pm" in args and "revoke" in args:
                idx = args.index("revoke")
                if idx + 2 < len(args):
                    granted.discard(args[idx + 2])
                return b""
            return b""

        with patch.object(dev, "_run_adb", side_effect=fake_adb):
            r = dev.manage_permissions("emulator-5554", "com.demo.app", "grant", ["camera"])
            self.assertTrue(r["ok"])
            cam = next(x for x in r["items"] if x["key"] == "camera")
            self.assertTrue(cam["granted"])

            r2 = dev.manage_permissions("emulator-5554", "com.demo.app", "revoke", ["camera"])
            cam2 = next(x for x in r2["items"] if x["key"] == "camera")
            self.assertFalse(cam2["granted"])

            # PID 作为包名应被拒绝
            r3 = dev.manage_permissions("emulator-5554", "12345", "grant", ["camera"])
            self.assertFalse(r3["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
