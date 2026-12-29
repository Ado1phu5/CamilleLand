"""合规检测报告导出：Excel（openpyxl）与 Word（python-docx）。"""

import time
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from .models import DATA_DIR, MODULE_LABELS, RULES_META

LEVEL_CN = {"high": "高危", "medium": "中危", "low": "低危", "none": "常规"}
LEVEL_ORDER = {"high": 0, "medium": 1, "low": 2, "none": 3}
RULE_NAMES = {r["rule_id"]: r["name"] for r in RULES_META}

RULE_DESC = {
    "R1": (
        "检测目的：核查应用是否严格遵守隐私政策明示同意机制，杜绝在用户授权前擅自收集个人信息。",
        "应用在用户同意隐私政策前，未遵循最小必要原则即调用系统接口收集设备标识等个人信息，涉嫌违反个人信息保护法关于告知同意的基本要求。",
        "整改建议：将个人信息采集接口统一收敛至隐私政策同意回调之后执行；设置 T0 前置拦截校验，未获用户明示同意前禁止初始化第三方 SDK 及采集逻辑。",
    ),
    "R2": (
        "检测目的：核查第三方 SDK 收集个人信息的行为是否受控，防止 SDK 私自超范围采集。",
        "第三方 SDK 在业务场景中独立发起个人信息收集行为，宿主应用未能有效管控 SDK 采集范围与时机，存在超出隐私政策披露范围收集个人信息的风险。",
        "整改建议：升级第三方 SDK 至合规最新版本并关闭非必要采集开关；在隐私政策中逐项明示 SDK 收集目的与范围，在用户同意隐私政策后再延迟初始化。",
    ),
    "R3": (
        "检测目的：核查敏感权限申请时机是否合规，保障用户在充分知情后的自主选择权。",
        "应用在用户同意隐私政策前即发起敏感权限申请，未在特定业务场景触发时按需申请，违背最小必要与场景化授权原则，易引发用户误授权或拒绝使用。",
        "整改建议：将敏感权限申请移至具体业务功能触发节点且在隐私政策同意后进行；申请弹窗前同步展示用途说明，拒绝授权后不得阻断无关核心功能。",
    ),
    "R4": (
        "检测目的：核查敏感数据接口调用频次与业务场景的匹配性，识别高频或超范围读取行为。",
        "在极短时间内对同一敏感接口或剪贴板等数据源进行高频重复读取，明显超出业务功能实现所需的合理频次，存在超范围收集或过度索取权限的合规隐患。",
        "整改建议：优化敏感接口调用频率并引入本地缓存与结果复用机制；仅在确有必要的业务节点读取剪贴板或设备信息，对单次会话读取次数设置上限。",
    ),
    "R5": (
        "检测目的：核查应用在运行时权限未授予或权限弹窗结果未返回前，是否违规调用敏感数据接口。",
        "应用在对应敏感权限未授予或已拒绝、以及权限弹窗结果未返回的窗口期内，即调用位置、设备标识、相机、麦克风等敏感接口，未尊重用户授权结果。",
        "整改建议：调用敏感接口前先检查权限授予状态并等待权限申请回调明确返回；仅在权限授予成功后执行读取逻辑，权限被拒绝时提供非敏感降级方案，禁止绕过权限持续探测。",
    ),
}


def _fmt_ts(ts_ms) -> str:
    if not ts_ms:
        return "-"
    try:
        t = float(ts_ms) / 1000.0
        lt = time.localtime(t)
        return time.strftime("%Y-%m-%d %H:%M:%S", lt) + f".{int(ts_ms % 1000):03d}"
    except Exception:
        return str(ts_ms)


def _aggregate_issues(events: list[dict]) -> list[dict]:
    groups = {}
    for ev in events:
        rules = ev.get("rules") or []
        if not rules and ev.get("verdict_level") not in (None, "", "none"):
            rules = [{"rule_id": "R1", "name": RULE_NAMES.get("R1", "违规"), "level": ev["verdict_level"]}]
        for r in rules:
            rid = r.get("rule_id") or "R?"
            key = (rid, ev.get("subject") or "APP本身")
            g = groups.setdefault(key, {
                "rule_id": rid,
                "rule_name": r.get("name") or RULE_NAMES.get(rid, rid),
                "level": r.get("level") or "medium",
                "subject": ev.get("subject") or "APP本身",
                "hits": 0,
                "modules": [],
                "actions": [],
                "ts_list": [],
                "arg_samples": [],
                "stacks": "",
                "screenshots": [],
            })
            try:
                g["hits"] += max(1, int(ev.get("count") or 1))
            except Exception:
                g["hits"] += 1
            if LEVEL_ORDER.get(g["level"], 3) > LEVEL_ORDER.get(r.get("level"), 3):
                g["level"] = r.get("level")
            m = ev.get("module") or ""
            if m and m not in g["modules"]:
                g["modules"].append(m)
            a = ev.get("action") or ""
            if a and a not in g["actions"]:
                g["actions"].append(a)
            if ev.get("ts_ms"):
                g["ts_list"].append(int(ev["ts_ms"]))
            arg = ev.get("arg") or ""
            if arg and arg not in g["arg_samples"] and len(g["arg_samples"]) < 3:
                g["arg_samples"].append(arg)
            if not g["stacks"] and ev.get("stacks"):
                g["stacks"] = ev["stacks"]
            sc = ev.get("screenshot")
            if sc and sc not in g["screenshots"]:
                g["screenshots"].append(sc)
    out = sorted(groups.values(), key=lambda g: (LEVEL_ORDER.get(g["level"], 3), -g["hits"]))
    return out


def export_excel(session_id: str, storage, sdk_matcher=None) -> Path:
    out_dir = DATA_DIR / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{session_id}_privacy_report.xlsx"

    events = storage.list_events(session_id, limit=100000)
    issues = _aggregate_issues(events)

    wb = Workbook()
    ws1 = wb.active
    ws1.title = "合规问题汇总"
    ws2 = wb.create_sheet("全部行为轨迹")

    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    thin = Side(style="thin", color="D0D7DE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    level_fills = {
        "high": PatternFill("solid", fgColor="FEE2E2"),
        "medium": PatternFill("solid", fgColor="FEF3C7"),
        "low": PatternFill("solid", fgColor="DBEAFE"),
    }

    headers1 = ["序号", "问题规则", "风险等级", "命中次数", "行为主体", "操作行为示例", "涉及模块", "首次时间", "末次时间", "代表参数"]
    ws1.append(headers1)
    for i, g in enumerate(issues, 1):
        ts_list = g["ts_list"]
        first_ts = _fmt_ts(min(ts_list)) if ts_list else "-"
        last_ts = _fmt_ts(max(ts_list)) if ts_list else "-"
        mod_str = "、".join(MODULE_LABELS.get(m, m) for m in g["modules"])
        ws1.append([
            i, g["rule_name"], LEVEL_CN.get(g["level"], g["level"]), g["hits"], g["subject"],
            " / ".join(g["actions"][:3]), mod_str, first_ts, last_ts, "\n".join(g["arg_samples"])[:500],
        ])
        row_idx = ws1.max_row
        fill = level_fills.get(g["level"])
        if fill:
            ws1.cell(row=row_idx, column=3).fill = fill

    headers2 = ["隐私政策状态", "时间点", "行为主体", "操作行为", "行为描述", "传入参数", "调用堆栈", "命中规则"]
    ws2.append(headers2)
    for ev in events:
        rule_str = "、".join(r.get("name", r.get("rule_id", "")) for r in (ev.get("rules") or [])) or "未命中"
        ws2.append([
            "同意隐私政策前" if not ev.get("agreed") else "同意隐私政策后",
            _fmt_ts(ev.get("ts_ms")),
            ev.get("subject") or "APP本身",
            ev.get("action") or "",
            ev.get("messages") or "",
            ev.get("arg") or "",
            ev.get("stacks") or "",
            rule_str,
        ])

    for ws, widths in ((ws1, [8, 22, 10, 10, 20, 28, 22, 22, 22, 40]),
                       (ws2, [18, 22, 20, 22, 30, 32, 60, 28])):
        for idx, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(idx)].width = w
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(vertical="top", wrap_text=True)
                c.border = border
        ws.freeze_panes = "A2"
        ws.row_dimensions[1].height = 26

    wb.save(str(out_path))
    return out_path


def export_word(session_id: str, storage) -> Path:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt

    out_dir = DATA_DIR / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{session_id}_privacy_report.docx"

    sess = storage.get_session(session_id) or {}
    events = storage.list_events(session_id, limit=100000)
    issues = _aggregate_issues(events)
    risk_count = sum(1 for e in events if e.get("verdict_level") != "none")

    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    try:
        normal._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    except Exception:
        pass

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("Android App 隐私合规检测问题报告")
    run.bold = True
    run.font.size = Pt(18)

    table = doc.add_table(rows=3, cols=4)
    table.style = "Table Grid"
    info_rows = [
        ("包名", sess.get("package") or "-", "设备序列号", sess.get("device_serial") or "模拟/未指定"),
        ("开始时间", _fmt_ts(sess.get("created_at")), "T0同意时间", _fmt_ts(sess.get("t0_ts_ms")) if sess.get("t0_ts_ms") else "未标记同意"),
        ("事件总数", str(len(events)), "违规事件数", str(risk_count)),
    ]
    for r_idx, row_data in enumerate(info_rows):
        for c_idx, val in enumerate(row_data):
            cell = table.cell(r_idx, c_idx)
            cell.text = str(val)
            if c_idx % 2 == 0:
                for p in cell.paragraphs:
                    for rr in p.runs:
                        rr.bold = True

    doc.add_paragraph("")

    if not issues:
        doc.add_paragraph("本次检测未命中内置隐私合规风险规则，建议结合业务实际功能进一步人工复核。")
    else:
        for idx, g in enumerate(issues, 1):
            doc.add_heading(f"问题 {idx}：{g['rule_name']} - {g['subject']}", level=1)
            purpose, desc, advice = RULE_DESC.get(g["rule_id"], RULE_DESC["R1"])

            p = doc.add_paragraph()
            p.add_run("风险等级：").bold = True
            p.add_run(LEVEL_CN.get(g["level"], g["level"]))

            doc.add_paragraph(purpose)
            p = doc.add_paragraph()
            p.add_run("检测描述：").bold = True
            p.add_run(desc)

            mod_cn = "、".join(MODULE_LABELS.get(m, m) for m in g["modules"]) or "未知模块"
            entry = f"{mod_cn}；触发行为：{' / '.join(g['actions'][:3])}；涉及接口/参数摘要：{' ; '.join(g['arg_samples'])[:200] or '无参数'}"
            p = doc.add_paragraph()
            p.add_run("检测入口：").bold = True
            p.add_run(entry)

            ts_list = g["ts_list"]
            t_range = f"{_fmt_ts(min(ts_list))} 至 {_fmt_ts(max(ts_list))}" if ts_list else "-"
            p = doc.add_paragraph()
            p.add_run("检测过程：").bold = True
            p.add_run(f"在时间段 {t_range} 内共监测到相关行为 {g['hits']} 次（合并计数）。代表参数如下：")
            p_arg = doc.add_paragraph("\n".join(g["arg_samples"]) or "无参数")
            p_arg.paragraph_format.space_after = Pt(2)

            stack_lines = (g["stacks"] or "").splitlines()[:12]
            if stack_lines:
                p_stack = doc.add_paragraph("\n".join(stack_lines))
                for r in p_stack.runs:
                    r.font.name = "Consolas"
                    r.font.size = Pt(8)
                    try:
                        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
                    except Exception:
                        pass

            inserted = 0
            for sc in g["screenshots"]:
                if inserted >= 2:
                    break
                img_path = DATA_DIR / "evidence" / sc
                if img_path.is_file():
                    try:
                        doc.add_picture(str(img_path), width=Cm(7.5))
                        inserted += 1
                    except Exception:
                        pass
            if inserted == 0:
                doc.add_paragraph("本次未采集到屏幕快照")

            doc.add_paragraph(advice)

    doc.add_heading("合规说明", level=1)
    doc.add_paragraph(
        "本报告由 Camille Island 基于 Frida 动态插桩检测自动生成。判定依据参考《中华人民共和国个人信息保护法》、"
        "《中华人民共和国网络安全法》及《App 违法违规收集使用个人信息行为认定方法》等相关法规与标准。"
        "报告结果用于辅助研发与合规团队定位风险点，最终合规结论需结合实际业务场景、隐私政策文本及人工复测综合确认。"
    )
    doc.save(str(out_path))
    return out_path
