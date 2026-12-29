"""Gadget 插桩与权限/工具辅助模块单元测试（无需真机）。"""

import sys
import tempfile
import unittest
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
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


class TestGadgetPortsAndRetry(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="gadget_port_test_"))
        self._ports_patch = patch.object(g, "GADGET_PORTS_FILE", self.tmp / "gadget_ports.json")
        self._ports_patch.start()
        with g._recent_lock:
            self._saved_recent = set(g._recent_ports)
            g._recent_ports.clear()

    def tearDown(self):
        with g._recent_lock:
            g._recent_ports.clear()
            g._recent_ports.update(self._saved_recent)
        self._ports_patch.stop()
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    @staticmethod
    def _fake_proc_net_tcp(listen_ports):
        lines = ["  sl  local_address rem_address   st tx_queue rx_queue tr tm->when retrnsmt   uid  timeout inode"]
        for p in listen_ports:
            lines.append(f"   0: 0100007F:{p:04X} 00000000:0000 0A 00000000:00000000 00:00000000 00000000 10580        0 12345 1 0000000000000000 100 0 0 10 0")
        # 非 LISTEN(0A) 状态即使占用某高位端口也不应排除
        lines.append(f"   1: 0100007F:{23456:04X} 0100007F:{80:04X} 06 00000000:00000000 00:00000000 00000000 10580        0 0")
        return "\n".join(lines).encode()

    def test_pick_free_port_avoids_listening_recent_and_default(self):
        listening = {27042, 31000}
        fake_out = self._fake_proc_net_tcp(listening)
        with patch.object(g, "_run_adb", return_value=fake_out) as m_adb:
            self.assertEqual(g.list_device_listening_ports("DEV1"), {27042, 31000})
            picked = {g.pick_free_gadget_port("DEV1") for _ in range(20)}
            self.assertEqual(len(picked), 20)
            for p in picked:
                self.assertTrue(20000 <= p <= 55000)
                self.assertNotIn(p, listening)
                self.assertNotEqual(p, 23456)  # TIME_WAIT(06) 不排除，但 23456 也未被随机撞上时不冲突
            # 显式端口未占用：可用
            with self.assertRaises(RuntimeError):
                g.pick_free_gadget_port("DEV1", preferred=27042)
            with self.assertRaises(ValueError):
                g.pick_free_gadget_port("DEV1", preferred=80)
            self.assertEqual(g.pick_free_gadget_port("DEV1", preferred=45678), 45678)
            # 不触碰真实设备验证 _run_adb 调用参数含 /proc/net/tcp
            self.assertTrue(any("/proc/net/tcp" in " ".join(c.args[0]) for c in m_adb.call_args_list))

    def test_port_memory_roundtrip_and_session_setup_uses_recalled_port(self):
        g.remember_gadget_port("DEV1", "com.a.app", 34567)
        self.assertEqual(g.recall_gadget_port("DEV1", "com.a.app"), 34567)
        self.assertEqual(g.recall_gadget_port("DEV2", "com.a.app"), 0)
        self.assertEqual(g.recall_gadget_port("DEV1", "com.b.app"), 0)

        from island.core.session import HookSession
        import threading
        sess = HookSession.__new__(HookSession)
        sess.session_id = "test-gadget-port-sid"
        sess.package = "com.a.app"
        sess.options = {"launch_mode": "gadget"}  # 不传 gadget_port，应走记忆端口 34567
        sess._stop_event = threading.Event()
        sess.storage = None
        sess.callbacks = {}

        class _Proc:
            pid = 4321
            name = "Gadget"

        class _Dev:
            def enumerate_processes(self):
                return [_Proc()]

        class _Sess:
            pass

        attached = {}
        class _DM:
            def add_remote_device(self, addr):
                attached["addr"] = addr
                return _Dev()

        class _FM:
            @staticmethod
            def get_device_manager():
                return _DM()

        class _FakeAttachDev(_Dev):
            def attach(self, pid):
                attached["pid"] = pid
                return _Sess()

        class _DM2(_DM):
            def add_remote_device(self, addr):
                attached["addr"] = addr
                return _FakeAttachDev()

        _FM.get_device_manager = staticmethod(lambda: _DM2())
        adb_calls = []

        def fake_adb(args, serial=None, timeout=8):
            adb_calls.append(list(args))
            if args[:2] == ["shell", "pidof"]:
                return b"4321\n"
            return b""

        with patch("island.core.session._run_adb", side_effect=fake_adb), \
             patch.object(HookSession, "_force_stop_sync", return_value=None), \
             patch.object(HookSession, "_resolve_launcher_comp", return_value="com.a.app/.MainActivity"), \
             patch.object(HookSession, "_wake_and_start_activity", return_value=None):
            sess._setup_gadget_device(_FM, "DEV1")

        forwards = [c for c in adb_calls if c[:1] == ["forward"]]
        self.assertTrue(forwards)
        self.assertEqual(forwards[0][-1], "tcp:34567")
        self.assertEqual(attached["pid"], 4321)
        self.assertTrue(sess._gadget_remote_addr.startswith("127.0.0.1:"))

    @staticmethod
    def _fake_session(sid, status_seq, stop_flag):
        st = {"cur": list(status_seq), "state": {"status": status_seq[0], "error": "conn closed" if status_seq[0] == "error" else ""}}

        class _S:
            session_id = sid

            def get_state(self_inner):
                cur = st["cur"]
                val = cur.pop(0) if len(cur) > 1 else cur[0]
                st["state"] = {"status": val, "error": "conn closed" if val == "error" else ""}
                return dict(st["state"])

            def stop(self_inner):
                stop_flag.append(sid)

        return _S()

    def test_retry_stops_failed_session_and_succeeds_on_second_attempt(self):
        stopped = []
        created = []
        seqs = iter([["error"], ["starting", "running", "running"]])

        def create_fn(pkg, mode="frida", options=None):
            created.append((pkg, mode, dict(options)))
            return self._fake_session(f"s{len(created)}", next(seqs), stopped)

        logs = []
        sid, state = g.connect_gadget_session_with_retry(
            create_fn, "com.demo.app", {"launch_mode": "gadget", "gadget_port": 34567},
            max_attempts=3, ready_timeout_s=2.0, backoff_s=0.5, poll_interval_s=0.01,
            log=logs.append, sleep_fn=lambda _s: None,
        )
        self.assertEqual(sid, "s2")
        self.assertEqual(state["status"], "running")
        self.assertEqual(stopped, ["s1"])  # 失败会话已 stop，成功会话未 stop
        self.assertEqual(len(created), 2)
        self.assertTrue(all(o["gadget_port"] == 34567 for _, _, o in created))
        self.assertTrue(any("第 2 次尝试成功" in t for t in logs))

    def test_retry_all_fail_raises_runtime_error_and_stops_all(self):
        stopped = []
        for_kind = 0

        def create_fn(pkg, mode="frida", options=None):
            nonlocal for_kind
            for_kind += 1
            return self._fake_session(f"bad{for_kind}", ["error"], stopped)

        with self.assertRaises(RuntimeError) as ctx:
            g.connect_gadget_session_with_retry(
                create_fn, "com.demo.app", {}, max_attempts=3,
                ready_timeout_s=0.2, backoff_s=0.1, poll_interval_s=0.01, sleep_fn=lambda _s: None,
            )
        self.assertIn("3 次", str(ctx.exception))
        self.assertIn("conn closed", str(ctx.exception))
        self.assertEqual(stopped, ["bad1", "bad2", "bad3"])

    def test_retry_timeout_stuck_starting_stops_session(self):
        stopped = []

        def create_fn(pkg, mode="frida", options=None):
            return self._fake_session("stuck1", ["starting"], stopped)

        with self.assertRaises(RuntimeError):
            g.connect_gadget_session_with_retry(
                create_fn, "com.demo.app", {}, max_attempts=1,
                ready_timeout_s=0.06, backoff_s=0.01, poll_interval_s=0.01, sleep_fn=lambda s: __import__("time").sleep(min(s, 0.01)),
            )
        self.assertEqual(stopped, ["stuck1"])

    def test_submit_gadget_job_truthful_status_and_port_forward(self):
        serial = "offline-serial-port-test"
        build_calls = []

        def fake_build(**kw):
            build_calls.append(kw)
            return {"installed": True, "package": kw["package"], "serial": kw["serial"], "gadget_port": kw["gadget_port"] or 34567}

        jids = []
        try:
            with patch.object(g, "build_and_install_gadget", side_effect=fake_build):
                # 1) on_built 抛错 -> job 必须是 error 且 session_id 为空
                jid1 = g.submit_gadget_job(
                    {"serial": serial, "package": "com.demo.app", "gadget_port": 34567},
                    on_built=lambda _r: (_ for _ in ()).throw(RuntimeError("Gadget 会话自动连接 3 次均未进入 running")),
                )
                jids.append(jid1)
                # 2) on_built 成功 -> job done 且带 session_id
                jid2 = g.submit_gadget_job(
                    {"serial": serial + "2", "package": "com.demo.app"},
                    on_built=lambda r: "sid-ok-" + str(r.get("gadget_port")),
                )
                jids.append(jid2)

            import time
            deadline = time.time() + 5
            while time.time() < deadline:
                j1, j2 = g.get_job(jid1), g.get_job(jid2)
                if j1["status"] != "running" and j2["status"] != "running":
                    break
                time.sleep(0.02)
            j1, j2 = g.get_job(jid1), g.get_job(jid2)
            self.assertEqual(j1["status"], "error")
            self.assertEqual(j1["session_id"], "")
            self.assertIn("3 次", j1["error"])
            self.assertEqual(build_calls[0]["gadget_port"], 34567)

            self.assertEqual(j2["status"], "done")
            self.assertTrue(j2["session_id"].startswith("sid-ok-"))
        finally:
            for jid in jids:
                with g._JOBS_LOCK:
                    g.GADGET_JOBS.pop(jid, None)


if __name__ == "__main__":
    unittest.main(verbosity=2)
