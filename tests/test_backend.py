"""Camille Island 后端核心单元测试（不依赖真机）。"""

import shutil
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from island.core.demo import DemoSession, make_demo_png
from island.core.evidence import EvidenceRing
from island.core.models import DATA_DIR, MODULES, PROJECT_ROOT
from island.core.report import RULE_DESC, export_excel, export_word
from island.core.rules import RuleEngine, default_rule_config
from island.core.sdk_matcher import SdkMatcher
from island.core.storage import Storage


class TestSdkMatcher(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.matcher = SdkMatcher()

    def test_topmost_business_frame_priority_and_system_skip(self):
        stacks = "\n".join([
            " at android.telephony.TelephonyManager.getImei(TelephonyManager.java:100)",
            " at java.lang.Thread.run(Thread.java:919)",
            " at com.amap.api.location.AMapLocationClient.getLastKnownLocation(SourceFile:55)",
            " at com.umeng.analytics.MobclickAgent.onResume(SourceFile:188)",
            " at com.example.app.MainActivity.onCreate(MainActivity.java:20)",
        ])
        res = self.matcher.identify(stacks)
        self.assertTrue(res["is_third_party"])
        self.assertEqual(res["subject"], "高德SDK")  # 栈顶非系统业务帧优先
        sdk_names = {s["sdk_name"] for s in res["matched_sdks"]}
        self.assertIn("高德SDK", sdk_names)
        self.assertIn("友盟统计分析平台", sdk_names)
        self.assertGreaterEqual(len(res["matched_sdks"]), 2)

    def test_pure_system_or_app_stack_returns_app(self):
        sys_stack = " at java.lang.String.length(String.java:1)\n at android.app.Activity.onCreate(Activity.java:2)"
        res = self.matcher.identify(sys_stack)
        self.assertFalse(res["is_third_party"])
        self.assertEqual(res["subject"], "APP本身")
        res2 = self.matcher.identify(" at com.example.self.Check.doIt(Check.java:1)")
        self.assertEqual(res2["subject"], "APP本身")

    def test_prefix_boundary(self):
        # 不能误匹配 com.amap.api2.xxx
        res = self.matcher.identify(" at com.amap.api2.other.Fake.run(SourceFile:1)")
        self.assertEqual(res["subject"], "APP本身")


class TestRuleEngine(unittest.TestCase):
    def setUp(self):
        self.engine = RuleEngine()

    @staticmethod
    def ids(hits):
        return {h["rule_id"] for h in hits}

    def test_r1_and_agreed_switch(self):
        ev = {"module": "system", "action": "获取AndroidId", "messages": "读ID", "subject": "APP本身", "is_third_party": False}
        self.assertIn("R1", self.ids(self.engine.evaluate(ev, False)))
        self.assertNotIn("R1", self.ids(self.engine.evaluate(ev, True)))

    def test_r2_third_party_level_escalation(self):
        ev = {"module": "network", "action": "上报", "subject": "友盟统计分析平台", "is_third_party": True}
        h_pre = self.engine.evaluate(ev, False)
        r2_pre = [h for h in h_pre if h["rule_id"] == "R2"][0]
        self.assertEqual(r2_pre["level"], "high")
        h_post = self.engine.evaluate(ev, True)
        ids_post = self.ids(h_post)
        self.assertNotIn("R1", ids_post)
        r2_post = [h for h in h_post if h["rule_id"] == "R2"][0]
        self.assertEqual(r2_post["level"], "medium")

    def test_r3_permission_module(self):
        ev = {"module": "permission", "action": "requestPermissions", "subject": "APP本身", "is_third_party": False}
        ids_pre = self.ids(self.engine.evaluate(ev, False))
        self.assertIn("R3", ids_pre)
        self.assertNotIn("R1", ids_pre)
        self.assertEqual(self.engine.evaluate(ev, True), [])

    def test_r4_sliding_window_and_clipboard(self):
        ev = {"module": "phone", "action": "getImei", "messages": "IMEI", "subject": "某SDK", "is_third_party": True, "count": 1}
        # 前3次不超过阈值3，第4次超过 -> 命中 R4
        for i in range(3):
            hits = self.engine.evaluate(ev, True)
            self.assertNotIn("R4", self.ids(hits), f"第{i+1}次不应触发R4")
        self.assertIn("R4", self.ids(self.engine.evaluate(ev, True)))

        clip = {"module": "system", "action": "getPrimaryClip", "messages": "读取剪贴板", "subject": "APP本身", "count": 4}
        # 4 + 4 + 4 = 12 > 10（剪贴板阈值）
        self.assertNotIn("R4", self.ids(self.engine.evaluate(clip, True)))
        self.assertNotIn("R4", self.ids(self.engine.evaluate(clip, True)))
        self.assertIn("R4", self.ids(self.engine.evaluate(clip, True)))

        # 阶梯触发不刷屏：阈值 3（total > 3 触发）时连续 8 次应在第 4、7 次命中，期间不重复刷屏
        fresh_engine = RuleEngine()
        seq = ["R4" in self.ids(fresh_engine.evaluate(ev, True)) for _ in range(8)]
        self.assertEqual(seq, [False, False, False, True, False, False, True, False])

    def test_update_config_disables_rule(self):
        cfg = default_rule_config()
        cfg["R1"]["enabled"] = False
        self.engine.update_config(cfg)
        ev = {"module": "system", "action": "x", "is_third_party": False}
        self.assertNotIn("R1", self.ids(self.engine.evaluate(ev, False)))


class TestStorageAndEvidence(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="island_test_"))
        self.storage = Storage(db_path=self.tmp / "test.db")

    def tearDown(self):
        self.storage.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_storage_crud_and_filters(self):
        sid = "test-storage-sid"
        self.storage.create_session(sid, "com.x.test", "SERIAL1", {"use_modules": ["system"]}, mode="demo")
        self.storage.update_session(sid, status="running", agreed=True, t0_ts_ms=12345)
        s = self.storage.get_session(sid)
        self.assertIsNotNone(s)
        self.assertTrue(s["agreed"])
        self.assertEqual(s["status"], "running")
        self.assertEqual(s["t0_ts_ms"], 12345)
        self.assertTrue(len(self.storage.list_sessions()) >= 1)

        id1 = self.storage.insert_event(sid, {
            "ts_ms": 1000, "module": "system", "action": "a1", "verdict_level": "none",
            "rules": [], "subject": "APP本身", "is_third_party": False, "agreed": False, "screenshot": None,
        })
        id2 = self.storage.insert_event(sid, {
            "ts_ms": 2000, "module": "phone", "action": "a2", "verdict_level": "high",
            "rules": [{"rule_id": "R1", "name": "同意前收集个人信息", "level": "high"}],
            "subject": "友盟", "is_third_party": True, "agreed": False, "screenshot": "x/y.png",
        })
        self.assertLess(id1, id2)
        self.assertEqual(len(self.storage.list_events(sid)), 2)
        self.assertEqual(len(self.storage.list_events(sid, after_id=id1)), 1)
        self.assertEqual(len(self.storage.list_events(sid, only_risk=True)), 1)
        self.assertEqual(len(self.storage.list_events(sid, module="phone")), 1)
        self.assertEqual(len(self.storage.list_events(sid, module="location")), 0)
        risk_ev = self.storage.list_events(sid, only_risk=True)[0]
        self.assertEqual(risk_ev["rules"][0]["rule_id"], "R1")
        self.assertIs(risk_ev["is_third_party"], True)
        self.assertIs(risk_ev["agreed"], False)

        m = self.storage.add_marker(sid, 12345, "agree", "用户点击同意并继续 (T0)")
        self.assertIn("id", m)
        self.assertEqual(len(self.storage.list_markers(sid)), 1)

        h = self.storage.upsert_custom_hook({"class_name": "com.x.A", "method_name": "$init", "args": ["int"], "action": "构造"})
        self.assertTrue(h["enabled"])
        h2 = self.storage.upsert_custom_hook({"id": h["id"], "class_name": "com.x.A", "method_name": "foo", "enabled": False})
        self.assertEqual(h2["method_name"], "foo")
        self.assertEqual(len(self.storage.list_custom_hooks(only_enabled=True)), 0)
        self.storage.delete_custom_hook(h["id"])
        self.assertEqual(len(self.storage.list_custom_hooks()), 0)

    def test_evidence_ring_real_png_save_and_reuse(self):
        ring = EvidenceRing(max_age_sec=10)
        self.assertIsNone(ring.save_evidence("nonexist", 1000))
        ts1 = 1700000000000
        ring.add_frame(make_demo_png(1, False), ts1)
        sid = "unittest_evidence_ring"
        try:
            rel1 = ring.save_evidence(sid, ts1 + 50)
            self.assertEqual(rel1, f"{sid}/ev_{ts1}.png")
            p1 = DATA_DIR / "evidence" / rel1
            self.assertTrue(p1.is_file())
            self.assertGreater(p1.stat().st_size, 100)
            # cooldown 内且同一帧 -> 复用路径
            rel2 = ring.save_evidence(sid, ts1 + 100, cooldown_ms=500)
            self.assertEqual(rel1, rel2)
            self.assertIsNotNone(ring.latest_frame_png())
        finally:
            shutil.rmtree(DATA_DIR / "evidence" / sid, ignore_errors=True)


class TestDemoSessionAndReport(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="island_demo_"))
        self.storage = Storage(db_path=self.tmp / "demo.db")
        self.sid = None

    def tearDown(self):
        self.storage.close()
        if self.sid:
            shutil.rmtree(DATA_DIR / "evidence" / self.sid, ignore_errors=True)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_full_lifecycle_and_reports(self):
        matcher = SdkMatcher()
        events = []
        statuses = []
        lock = threading.Lock()

        def on_event(ev):
            with lock:
                events.append(ev)

        def on_status(st):
            with lock:
                statuses.append(st)

        hooks_saved = self.storage.upsert_custom_hook({"class_name": "com.x.Demo", "method_name": "foo", "args": [], "action": "测试Hook"})
        self.storage.upsert_custom_hook({"id": hooks_saved["id"], "class_name": "com.x.Demo", "method_name": "foo", "enabled": False})

        sid = "demo-test-" + str(int(time.time()))
        self.sid = sid
        self.storage.create_session(sid, "com.example.demo", None, {}, mode="demo")
        sess = DemoSession(sid, "com.example.demo", {}, {
            "on_event": on_event, "on_status": on_status,
        }, self.storage, matcher, rule_engine=RuleEngine())
        def wait_for(cond, timeout=8.0, interval=0.1):
            deadline = time.time() + timeout
            while time.time() < deadline:
                if cond():
                    return True
                time.sleep(interval)
            return cond()

        sess.start()
        try:
            self.assertEqual(sess.get_state()["status"], "running")
            self.assertEqual(sess.get_state()["mode"], "demo")

            def pre_ready():
                with lock:
                    return len([e for e in events if not e["agreed"]]) >= 2

            self.assertTrue(wait_for(pre_ready, timeout=8.0), "同意前应在超时前产生至少2条事件")
            res_agree = sess.set_agreed(True)
            self.assertTrue(res_agree["agreed"])
            self.assertIsNotNone(res_agree["t0_ts_ms"])

            def post_ready():
                with lock:
                    return len([e for e in events if e["agreed"]]) >= 2

            self.assertTrue(wait_for(post_ready, timeout=8.0), "同意后应在超时前产生至少2条事件")

            with lock:
                pre_events = [e for e in events if not e["agreed"]]
                post_events = [e for e in events if e["agreed"]]
            self.assertTrue(pre_events)
            self.assertTrue(post_events)
            # 同意后不再命中 R1 / R3
            for e in post_events:
                rids = {r["rule_id"] for r in e["rules"]}
                self.assertNotIn("R1", rids)
                self.assertNotIn("R3", rids)

            # 截图真实生成且非空
            with_shot = [e for e in events if e.get("screenshot")]
            self.assertTrue(with_shot, "demo 事件应带截图证据")
            for e in with_shot[:5]:
                p = DATA_DIR / "evidence" / e["screenshot"]
                self.assertTrue(p.is_file())
                self.assertGreater(p.stat().st_size, 100)

            # 模块热开关
            sess.set_module("location", False)
            self.assertNotIn("location", sess.get_state()["enabled_modules"])

            # 自定义 hook 热添加
            sess.add_custom_hook({"class_name": "com.x.B", "method_name": "bar", "args": ["a"], "action": "调用B"})
        finally:
            sess.stop()
            sess.stop()  # 幂等验证

        st = sess.get_state()
        self.assertEqual(st["status"], "stopped")
        db_ev = self.storage.list_events(sid, limit=10000)
        self.assertEqual(st["stats"]["total"], len(db_ev))
        self.assertEqual(st["stats"]["risk"], sum(1 for e in db_ev if e["verdict_level"] != "none"))
        self.assertEqual(st["stats"]["high"], sum(1 for e in db_ev if e["verdict_level"] == "high"))
        self.assertEqual(st["stats"]["medium"], sum(1 for e in db_ev if e["verdict_level"] == "medium"))
        self.assertGreaterEqual(st["stats"]["sdk_count"], 1)
        self.assertGreater(st["stats"]["high"], 0)

        markers = self.storage.list_markers(sid)
        kinds = {m["kind"] for m in markers}
        self.assertTrue({"start", "agree", "stop"}.issubset(kinds))

        # 规则描述文案长度校验（50~80字）
        for rid, (_p, d, a) in RULE_DESC.items():
            self.assertTrue(50 <= len(d) <= 80, f"{rid} 检测描述长度不合规: {len(d)}")
            self.assertTrue(50 <= len(a) <= 90, f"{rid} 整改建议长度异常: {len(a)}")

        xlsx_path = export_excel(sid, self.storage, matcher)
        docx_path = export_word(sid, self.storage)
        self.assertTrue(xlsx_path.is_file() and xlsx_path.stat().st_size > 5120)
        self.assertTrue(docx_path.is_file() and docx_path.stat().st_size > 5120)

        from openpyxl import load_workbook
        wb = load_workbook(str(xlsx_path))
        self.assertIn("合规问题汇总", wb.sheetnames)
        self.assertIn("全部行为轨迹", wb.sheetnames)
        self.assertGreater(wb["全部行为轨迹"].max_row, 2)

        import docx
        doc = docx.Document(str(docx_path))
        self.assertTrue(any("Android App 隐私合规检测问题报告" in p.text for p in doc.paragraphs))
        self.assertTrue(any("问题 1" in p.text for p in doc.paragraphs))


if __name__ == "__main__":
    unittest.main(verbosity=2)
