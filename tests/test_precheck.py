import sys
import pathlib

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from island.core import device as dev


class TestPrecheckBlocking(unittest.TestCase):
    def _fake_env(self, root_ok=False, abi="x86_64", adb_online=True, se="Enforcing"):
        _SU_MODE_CACHE_clear = getattr(dev, "_SU_MODE_CACHE", {})
        _SU_MODE_CACHE_clear.clear()

        def fake_run(cmd, capture_output=True, timeout=10, creationflags=0, **kw):
            s = " ".join(str(x) for x in cmd)
            m = MagicMock()
            m.returncode = 0
            m.stderr = b""
            if "get-state" in s:
                m.stdout = b"device\n" if adb_online else b""
                if not adb_online:
                    m.returncode = 1
                    m.stderr = b"error: device offline"
            elif cmd[1] == "root" or (len(cmd) > 1 and cmd[1] == "-s" and "root" in cmd):
                m.stdout = b"adbd restarting as root\n"
            else:
                m.stdout = b""
            return m

        def fake_adb(args, serial=None, timeout=5.0):
            s = " ".join(args)
            if "get-state" in s:
                if not adb_online:
                    raise RuntimeError("error: device offline")
                return b"device\n"
            if "devices" in s:
                return b"List of devices attached\nemulator-5554\tdevice\n" if adb_online else b"List of devices attached\n"
            if "ro.product.cpu.abi" in s:
                return (abi + "\nSEP\n14\nSEP\n34\nSEP\n" + se + "\n").encode()
            raise RuntimeError("unexpected adb call: " + s)

        def fake_su(serial, inner, timeout=8.0):
            if inner == "id":
                if root_ok:
                    return "uid=0(root) gid=0(root) context=u:r:su:s0\n"
                raise RuntimeError("su: not found")
            if "INSTALLED" in inner:
                import frida as _f
                return "INSTALLED\n" + _f.__version__ + "\n"
            if "pidof" in inner:
                return "1234\n"
            if "mv -f" in inner or "chmod" in inner:
                return ""
            raise RuntimeError("unexpected su: " + inner)

        return fake_run, fake_adb, fake_su

    def test_non_root_blocks_and_never_downloads(self):
        fr, fa, fs = self._fake_env(root_ok=False)
        with patch("subprocess.run", side_effect=fr), \
             patch.object(dev, "_run_adb", side_effect=fa), \
             patch.object(dev, "_run_adb_retry", side_effect=lambda a, **k: fa(a)), \
             patch.object(dev, "_run_su", side_effect=fs), \
             patch.object(dev, "_ensure_local_frida_server") as mock_dl:
            r = dev.start_frida_server("emulator-5554")
            print("non-root blocked result:", r["message"][:120])
            self.assertFalse(r["ok"])
            self.assertTrue(r.get("precheck_blocked"))
            mock_dl.assert_not_called()

    def test_bad_arch_blocks_and_never_downloads(self):
        fr, fa, fs = self._fake_env(root_ok=True, abi="riscv64")
        with patch("subprocess.run", side_effect=fr), \
             patch.object(dev, "_run_adb", side_effect=fa), \
             patch.object(dev, "_run_adb_retry", side_effect=lambda a, **k: fa(a)), \
             patch.object(dev, "_run_su", side_effect=fs), \
             patch.object(dev, "_ensure_local_frida_server") as mock_dl:
            r = dev.start_frida_server("emulator-5554")
            print("bad-arch blocked result:", r["message"][:120])
            self.assertFalse(r["ok"])
            self.assertTrue(r.get("precheck_blocked"))
            mock_dl.assert_not_called()

    def test_root_ok_with_selinux_warn_passes_precheck(self):
        fr, fa, fs = self._fake_env(root_ok=True, se="Enforcing")
        with patch("subprocess.run", side_effect=fr), \
             patch.object(dev, "_run_adb", side_effect=fa), \
             patch.object(dev, "_run_adb_retry", side_effect=lambda a, **k: fa(a)), \
             patch.object(dev, "_run_su", side_effect=fs), \
             patch.object(dev, "check_frida_server", return_value=True):
            rep = dev.check_device_readiness("emulator-5554")
            self.assertTrue(rep["ready"], rep)
            se_item = [c for c in rep["checks"] if c["key"] == "selinux"][0]
            self.assertEqual(se_item["status"], "warn")
            r = dev.start_frida_server("emulator-5554")
            self.assertTrue(r["ok"], r)
            print("root ok with selinux warn passes OK:", r["message"])

    def test_no_device_blocks_cleanly(self):
        fr, fa, fs = self._fake_env(adb_online=False)
        with patch("subprocess.run", side_effect=fr), \
             patch.object(dev, "_run_adb", side_effect=fa):
            r = dev.start_frida_server("emulator-5554")
            self.assertFalse(r["ok"])
            self.assertTrue(r.get("precheck_blocked"))
            print("no-device blocked cleanly:", r["message"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
