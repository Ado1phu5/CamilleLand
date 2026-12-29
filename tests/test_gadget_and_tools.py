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


class TestUninstallIdempotency(unittest.TestCase):
    def test_skip_uninstall_when_package_not_installed(self):
        logs = []
        calls = []

        def fake_adb(args, serial=None, timeout=8):
            calls.append(args)
            if "path" in args:
                return b""  # 未安装
            raise RuntimeError("Failure [DELETE_FAILED_INTERNAL_ERROR]")

        with patch.object(g, "_run_adb", side_effect=fake_adb):
            did = g.ensure_package_uninstalled("3065x", "com.camilleland.testapp", log=logs.append)
        self.assertFalse(did)
        self.assertEqual(len(calls), 1)  # 只探测 path，未发起 uninstall
        self.assertIn("跳过卸载", logs[0])

    def test_uninstall_when_installed_and_failure_message_has_stdout(self):
        state = {"installed": True}

        def fake_adb(args, serial=None, timeout=8):
            if "path" in args:
                return b"package:/data/app/~~abc/base.apk\n" if state["installed"] else b""
            if "uninstall" in args:
                state["installed"] = False
                return b"Success\n"
            return b""

        with patch.object(g, "_run_adb", side_effect=fake_adb):
            did = g.ensure_package_uninstalled("emulator-5554", "com.demo", log=lambda m: None)
        self.assertTrue(did)
        self.assertFalse(state["installed"])

        # _run_adb 在 returncode != 0 且 stderr 为空时，应把 stdout 的 Failure 原因抛出来
        import subprocess as sp

        fake_proc = sp.CompletedProcess(args=["adb"], returncode=1, stdout=b"Failure [DELETE_FAILED_INTERNAL_ERROR]", stderr=b"")
        with patch.object(dev.subprocess, "run", return_value=fake_proc):
            with self.assertRaises(RuntimeError) as ctx:
                dev._run_adb(["shell", "pm", "uninstall", "not.installed"], serial="x", timeout=5)
        self.assertIn("DELETE_FAILED_INTERNAL_ERROR", str(ctx.exception))


class TestInternetPermissionAndConcurrency(unittest.TestCase):
    def test_ensure_internet_permission_inserts_once_and_idempotent(self):
        with tempfile.TemporaryDirectory() as td:
            wd = Path(td)
            (wd / "AndroidManifest.xml").write_text(
                '<?xml version="1.0" encoding="utf-8"?>\n'
                '<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="com.demo">\n'
                '  <application android:label="Demo"><activity android:name=".Main" /></application>\n'
                '</manifest>\n',
                encoding="utf-8",
            )
            self.assertFalse(g._manifest_has_internet(wd))
            changed = g.ensure_internet_permission(wd)
            self.assertTrue(changed)
            self.assertTrue(g._manifest_has_internet(wd))
            txt = (wd / "AndroidManifest.xml").read_text(encoding="utf-8")
            self.assertIn('android:name="android.permission.INTERNET"', txt)
            self.assertLess(txt.index("uses-permission"), txt.index("<application"))
            # 幂等
            self.assertFalse(g.ensure_internet_permission(wd))

    def test_ensure_internet_rejects_binary_axml(self):
        with tempfile.TemporaryDirectory() as td:
            wd = Path(td)
            (wd / "AndroidManifest.xml").write_bytes(b"\x03\x00\x08\x00binary")
            with self.assertRaises(RuntimeError):
                g.ensure_internet_permission(wd)

    def test_duplicate_running_job_same_serial_rejected(self):
        from unittest.mock import patch
        fake_jobs = {
            "j_running": {"job_id": "j_running", "status": "running", "params_summary": {"serial": "dev1"}},
        }
        with patch.object(g, "GADGET_JOBS", fake_jobs):
            with self.assertRaises(RuntimeError) as ctx:
                g.submit_gadget_job({"serial": "dev1", "package": "com.demo"})
            self.assertIn("j_running", str(ctx.exception))
            # 不同 serial 不冲突：不启动真 worker，patch Thread
            class DummyThread:
                def __init__(self, *a, **kw): pass
                def start(self): pass
            with patch.object(g.threading, "Thread", DummyThread):
                jid = g.submit_gadget_job({"serial": "dev2", "package": "com.demo"})
            self.assertIn(jid, fake_jobs)


class TestBinaryAxmlPatch(unittest.TestCase):
    def test_patch_binary_manifest_adds_internet_and_fixes_enl(self):
        import struct

        # 手工构造最小合法二进制 AXML：字符串池 -> manifest -> uses-permission(LOCATION) -> application(extractNativeLibs=false)
        strs = [
            "manifest", "package", "com.demo", "uses-permission", "name",
            "android.permission.ACCESS_FINE_LOCATION", "application",
            "extractNativeLibs", "false", "http://schemas.android.com/apk/res/android",
        ]
        sp_chunk = g._axml_str_pool_chunk(strs, False, struct.pack("<HHIIIIII", 1, 28, 0, 0, 0, 0, 0, 0))

        def start_el(n_idx, attrs):
            size = 36 + 20 * len(attrs)
            buf = bytearray(size)
            struct.pack_into("<HHI", buf, 0, 0x0102, 16, size)
            struct.pack_into("<II", buf, 8, 1, 0xFFFFFFFF)
            struct.pack_into("<II", buf, 16, 0xFFFFFFFF, n_idx)
            struct.pack_into("<HHHHHH", buf, 24, 20, 20, len(attrs), 0, 0, 0)
            for i, (ns, aidx, vidx) in enumerate(attrs):
                ao = 36 + 20 * i
                struct.pack_into("<III", buf, ao, ns, aidx, vidx)
                struct.pack_into("<HBBI", buf, ao + 12, 8, 0, 0x03, vidx)
            return bytes(buf)

        def end_el(n_idx):
            buf = bytearray(24)
            struct.pack_into("<HHI", buf, 0, 0x0103, 16, 24)
            struct.pack_into("<II", buf, 8, 1, 0xFFFFFFFF)
            struct.pack_into("<II", buf, 16, 0xFFFFFFFF, n_idx)
            return bytes(buf)

        chunks = [
            start_el(0, [(0xFFFFFFFF, 1, 2)]), end_el(0),
            start_el(3, [(9, 4, 5)]), end_el(3),
            start_el(6, [(9, 7, 8)]), end_el(6),
            end_el(0),
        ]
        body = sp_chunk + b"".join(chunks)
        raw = bytearray(struct.pack("<HHI", 3, 8, 8 + len(body))) + body

        patched, info = g.patch_binary_axml_manifest(bytes(raw), add_internet=True, fix_enl=True)
        self.assertTrue(info["internet_added"])
        self.assertTrue(info["enl_fixed"])

        # 用独立解析器 _parse_axml 复核
        ev, _ = g._parse_axml(patched)
        perms = [a.get("name") for _, n, a in ev if n == "uses-permission"]
        self.assertEqual(sorted(perms), ["android.permission.ACCESS_FINE_LOCATION", "android.permission.INTERNET"])
        app_attrs = next(a for _, n, a in ev if n == "application")
        self.assertEqual(str(app_attrs.get("extractNativeLibs")), "true")

        # 幂等
        again, info2 = g.patch_binary_axml_manifest(patched, add_internet=True, fix_enl=True)
        self.assertFalse(info2["internet_added"])
        ev2, _ = g._parse_axml(again)
        perms2 = [a.get("name") for _, n, a in ev2 if n == "uses-permission"]
        self.assertEqual(perms2.count("android.permission.INTERNET"), 1)


class TestGadgetVersionIntegrity(unittest.TestCase):
    def test_rejects_wrong_version_legacy_and_redownloads(self):
        import lzma, struct
        from unittest.mock import patch

        ver = "17.99.9"
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cache_dir = root / "cache"
            legacy_dir = root / "legacy"
            cache_dir.mkdir()
            legacy_dir.mkdir()

            # 伪造一个架构正确但无版本号字符串的旧版 ELF libfrida-gadget.so
            fake_old = bytearray(b"\x7fELF" + b"\x00" * (1024 * 1024 + 64))
            struct.pack_into("<H", fake_old, 18, 183)  # arm64
            (legacy_dir / "libfrida-gadget.so").write_bytes(fake_old)
            # 缓存里同样被污染了一份错误版本
            (cache_dir / f"frida-gadget-{ver}-android-arm64.so").write_bytes(fake_old)

            # 正确版本的 xz 包
            good_so = bytes(fake_old) + b"\nfrida-gadget " + ver.encode() + b"\x00"

            def fake_download(url, target, timeout=180):
                Path(target).write_bytes(lzma.compress(good_so))

            with patch.object(g, "TOOLS_CACHE_DIR", cache_dir), \
                 patch.object(g, "LEGACY_GADGET_DIR", legacy_dir), \
                 patch.object(g, "_download_file", side_effect=fake_download) as dl:
                out = g.ensure_gadget_so(ver, "arm64-v8a")
                self.assertEqual(Path(out).read_bytes(), good_so)
                self.assertEqual(dl.call_count, 1)


class TestForceStopSync(unittest.TestCase):
    def test_waits_until_old_pid_exits_before_returning(self):
        from island.core.session import HookSession
        sess = HookSession.__new__(HookSession)
        seq = iter([b"12345\n", b"12345\n", b"\n"])
        calls = []

        def fake_adb(args, serial=None, timeout=8):
            calls.append(args)
            if "pidof" in args:
                return next(seq, b"")
            return b""

        with patch("island.core.session._run_adb", side_effect=fake_adb):
            sess._force_stop_sync("com.demo.app", "dev1", timeout_s=3.0)
        pidof_calls = [c for c in calls if "pidof" in c]
        self.assertEqual(len(pidof_calls), 3)
        self.assertIn("force-stop", calls[0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
