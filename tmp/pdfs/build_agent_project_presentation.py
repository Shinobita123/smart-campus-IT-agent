from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "output" / "pdf" / "pham-quoc-viet-agent-project-presentation.pdf"
SUMMARY_PATH = ROOT / "results" / "final_evaluation_summary.json"
RESULTS_PATH = ROOT / "results" / "final_evaluation.json"
REPEATABILITY_PATH = ROOT / "results" / "final_evaluation_repeatability.json"

WIDTH, HEIGHT = 960, 540
BG = HexColor("#FBFBF8")
NAVY = HexColor("#1D3343")
TEAL = HexColor("#00776E")
MUTED = HexColor("#536A7D")
LINE = HexColor("#D5DFE2")
PALE = HexColor("#F5EEDC")
GOLD = HexColor("#9A6500")
RED = HexColor("#B84237")
GREEN = HexColor("#00776E")
WHITE = HexColor("#FFFFFF")

FONT_REGULAR = Path(r"C:\Windows\Fonts\arial.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\arialbd.ttf")
if not FONT_REGULAR.is_file() or not FONT_BOLD.is_file():
    raise FileNotFoundError("Arial fonts are required to embed the presentation typeface.")
pdfmetrics.registerFont(TTFont("DeckArial", str(FONT_REGULAR)))
pdfmetrics.registerFont(TTFont("DeckArial-Bold", str(FONT_BOLD)))


def load_evidence() -> tuple[dict, list[dict], dict, Counter[str]]:
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    results = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    repeatability = json.loads(REPEATABILITY_PATH.read_text(encoding="utf-8"))
    status_counts = Counter(row["terminal_status"] for row in results)
    assert len(results) == summary["case_count"] == 30
    assert summary["totals"]["successful_cases"] == status_counts["success"] == 17
    assert summary["totals"]["actions_selected"] == 45
    assert summary["totals"]["valid_actions"] == 45
    assert summary["totals"]["effectful_actions"] == 24
    assert status_counts == Counter(
        {
            "success": 17,
            "action_limit": 6,
            "recovery_failed": 5,
            "unsupported_multiple_faults": 1,
            "unsupported_input": 1,
        }
    )
    assert repeatability["identical"] is True
    return summary, results, repeatability, status_counts


def paragraph(
    c: Canvas,
    value: str,
    x: float,
    top: float,
    width: float,
    size: float = 16,
    leading: float = 21,
    color= NAVY,
    bold: bool = False,
) -> float:
    font = "DeckArial-Bold" if bold else "DeckArial"
    style = ParagraphStyle(
        name="deck-copy",
        fontName=font,
        fontSize=size,
        leading=leading,
        textColor=color,
        alignment=TA_LEFT,
        spaceBefore=0,
        spaceAfter=0,
        allowWidows=0,
        allowOrphans=0,
    )
    safe = escape(value).replace("\n", "<br/>")
    item = Paragraph(safe, style)
    _, height = item.wrap(width, HEIGHT)
    item.drawOn(c, x, top - height)
    return height


def text(
    c: Canvas,
    value: str,
    x: float,
    y: float,
    size: float,
    color=NAVY,
    bold: bool = False,
    align: str = "left",
) -> None:
    c.setFillColor(color)
    c.setFont("DeckArial-Bold" if bold else "DeckArial", size)
    if align == "center":
        c.drawCentredString(x, y, value)
    elif align == "right":
        c.drawRightString(x, y, value)
    else:
        c.drawString(x, y, value)


def section(c: Canvas, title: str, x: float, y: float) -> None:
    text(c, title, x, y, 17.2, TEAL, bold=True)


def bullet(
    c: Canvas,
    value: str,
    x: float,
    top: float,
    width: float,
    size: float = 15.5,
    leading: float = 20,
    gap: float = 10,
) -> float:
    c.setFillColor(TEAL)
    c.circle(x + 4, top - 8, 3.2, stroke=0, fill=1)
    height = paragraph(c, value, x + 18, top, width - 18, size, leading)
    return top - height - gap


def header(c: Canvas, slide: int, title: str, subtitle: str) -> None:
    c.setFillColor(BG)
    c.rect(0, 0, WIDTH, HEIGHT, stroke=0, fill=1)
    c.setFillColor(TEAL)
    c.rect(0, 0, 7, HEIGHT, stroke=0, fill=1)
    text(c, title, 52, 489, 30, NAVY, bold=True)
    paragraph(c, subtitle, 54, 462, 852, 15.5, 19, MUTED)


def finish(c: Canvas, slide: int) -> None:
    c.setStrokeColor(LINE)
    c.setLineWidth(0.8)
    c.line(52, 40, 908, 40)
    text(c, "Pham Quoc Viet | CS4300", 54, 22, 10.2, MUTED)
    text(c, f"{slide:02d} / 05", 906, 22, 10.2, MUTED, align="right")
    c.showPage()


def arrow(c: Canvas, x1: float, x2: float, y: float) -> None:
    c.setStrokeColor(TEAL)
    c.setFillColor(TEAL)
    c.setLineWidth(1.6)
    c.line(x1, y, x2 - 6, y)
    path = c.beginPath()
    path.moveTo(x2 - 8, y + 4)
    path.lineTo(x2 - 2, y)
    path.lineTo(x2 - 8, y - 4)
    path.close()
    c.drawPath(path, stroke=0, fill=1)


def node(c: Canvas, x: float, y: float, w: float, h: float, title: str, detail: str) -> None:
    c.setFillColor(WHITE)
    c.setStrokeColor(TEAL)
    c.setLineWidth(1.1)
    c.roundRect(x, y, w, h, 7, stroke=1, fill=1)
    text(c, title, x + w / 2, y + h - 25, 14.2, NAVY, bold=True, align="center")
    text(c, detail, x + w / 2, y + 14, 11.5, MUTED, align="center")


def metric(c: Canvas, x: float, w: float, value: str, caption: str, sub: str = "") -> None:
    text(c, value, x, 406, 29, TEAL, bold=True)
    paragraph(c, caption, x, 376, w - 16, 14.8, 18, NAVY, bold=True)


def slide_one(c: Canvas) -> None:
    header(
        c,
        1,
        "Problem and Agent Task",
        "Students need clear first-line guidance; the implemented system is a scenario-driven offline simulator.",
    )
    left_x, left_w = 54, 405
    section(c, "Stakeholder need", left_x, 411)
    paragraph(
        c,
        "Students with campus Wi-Fi or Internet problems need a likely cause and a clear next step before contacting IT.",
        left_x,
        390,
        left_w,
        16,
        21,
    )
    section(c, "Intended use", left_x, 326)
    paragraph(
        c,
        "Demonstrate guided first-line troubleshooting and explain the result. The prototype accepts scenario inputs, not free-form student reports.",
        left_x,
        305,
        left_w,
        16,
        21,
    )
    section(c, "Target outcome", left_x, 222)
    paragraph(
        c,
        "Repair a visible fault, recheck for hidden cascades, then verify all five network checks or return a named stop status.",
        left_x,
        201,
        left_w,
        16,
        21,
    )

    right_x, right_w = 510, 397
    section(c, "Task environment", right_x, 411)
    labels = ["Wi-Fi", "IP", "Gateway", "DNS", "Internet"]
    box_w, gap, box_y, box_h = 69, 11, 346, 42
    for i in range(len(labels) - 1):
        x = right_x + i * (box_w + gap)
        arrow(c, x + box_w + 1, x + box_w + gap - 1, box_y + box_h / 2)
    for i, label in enumerate(labels):
        x = right_x + i * (box_w + gap)
        c.setFillColor(WHITE)
        c.setStrokeColor(TEAL)
        c.setLineWidth(1)
        c.roundRect(x, box_y, box_w, box_h, 6, stroke=1, fill=1)
        text(c, label, x + box_w / 2, box_y + 14, 12.6, NAVY, bold=True, align="center")
    paragraph(
        c,
        "The simulator reports Wi-Fi, IP, gateway, DNS, and Internet state plus available actions. Downstream checks may be unknown until an upstream link returns.",
        right_x,
        327,
        right_w,
        15.3,
        20,
        MUTED,
    )
    section(c, "Authority boundary", right_x, 230)
    paragraph(
        c,
        "The agent can choose only seven predefined simulated actions. It cannot change real devices, campus equipment, or network settings.",
        right_x,
        209,
        right_w,
        15.3,
        20,
    )

    c.setFillColor(PALE)
    c.roundRect(52, 69, 856, 58, 8, stroke=0, fill=1)
    text(c, "CURRENT USE", 68, 104, 12.7, GOLD, bold=True)
    paragraph(
        c,
        "Offline coursework demonstration only. No student support workflow or production permissions are connected.",
        68,
        96,
        820,
        14.8,
        18,
        NAVY,
    )
    finish(c, 1)


def slide_two(c: Canvas) -> None:
    header(
        c,
        2,
        "Solution Choice",
        "Propositional rules diagnose; Uniform Cost Search plans over explicit action effects and costs.",
    )
    flow = [
        ("Perceive", "5 facts + options"),
        ("Diagnose", "Logic rules"),
        ("Plan", "Lowest-cost path"),
        ("Apply one action", "Simulator only"),
        ("Recheck", "Verify or stop"),
    ]
    x0, box_w, gap, y, box_h = 58, 150, 24, 339, 73
    for i in range(len(flow) - 1):
        x = x0 + i * (box_w + gap)
        arrow(c, x + box_w + 1, x + box_w + gap - 1, y + box_h / 2)
    for i, (title, detail) in enumerate(flow):
        x = x0 + i * (box_w + gap)
        node(c, x, y, box_w, box_h, title, detail)
    text(
        c,
        "After every action, including a failed attempt, the agent observes again and replans.",
        480,
        315,
        14.3,
        MUTED,
        align="center",
    )

    section(c, "Why this strategy fits", 58, 277)
    cursor = 250
    cursor = bullet(
        c,
        "The environment has five finite facts and explicit action preconditions, effects, and fixed costs.",
        58,
        cursor,
        405,
        15.2,
        19,
        9,
    )
    cursor = bullet(
        c,
        "Logic rules diagnose one visible fault or stop on unsupported or inconclusive evidence.",
        58,
        cursor,
        405,
        15.2,
        19,
        9,
    )
    cursor = bullet(
        c,
        "UCS chooses a lowest-cost legal path to the diagnosed goal; failed actions are excluded from replanning.",
        58,
        cursor,
        405,
        15.2,
        19,
        9,
    )

    section(c, "Implemented components", 518, 277)
    cursor = 250
    cursor = bullet(
        c,
        "Offline network model with partial observations, seven permitted repairs, costs, and configurable failures.",
        518,
        cursor,
        390,
        15.2,
        19,
        9,
    )
    cursor = bullet(
        c,
        "Application loop executes one action, records its before/after state, and verifies the final five checks.",
        518,
        cursor,
        390,
        15.2,
        19,
        9,
    )
    cursor = bullet(
        c,
        "Traces retain percepts, diagnosis, plan cost, action result, verification, and terminal status.",
        518,
        cursor,
        390,
        15.2,
        19,
        9,
    )

    text(
        c,
        "An optional LLM action selector is implemented; the reported 30-case score uses deterministic local UCS.",
        58,
        63,
        12.8,
        MUTED,
    )
    finish(c, 2)


def slide_three(c: Canvas, summary: dict, records: list[dict], repeatability: dict, statuses: Counter[str]) -> None:
    header(
        c,
        3,
        "Evaluation and Measurement",
        "30 deterministic UCS cases scored diagnosis, verified goal, action legality, cost, and terminal outcome.",
    )
    metrics = summary["metrics"]
    totals = summary["totals"]
    col_w = 214
    metric(c, 58, col_w, f"{totals['successful_cases']}/{summary['case_count']}", f"verified goal reached ({metrics['resolution_success_rate'] * 100:.1f}%)")
    metric(c, 274, col_w, f"{totals['diagnoses_correct']}/{summary['case_count']}", "first diagnosis correct")
    metric(c, 490, col_w, f"{totals['valid_actions']}/{totals['actions_selected']}", "executed actions valid")
    metric(c, 706, col_w, f"{metrics['average_action_cost_per_case']:.2f}", "mean cost per case")
    for x in (266, 482, 698):
        c.setStrokeColor(LINE)
        c.setLineWidth(1)
        c.line(x, 332, x, 427)
    c.setStrokeColor(LINE)
    c.line(58, 323, 904, 323)

    text(
        c,
        f"Verification matched expected outcomes in {totals['verification_results_correct']}/{summary['case_count']} cases. "
        f"{totals['effectful_actions']}/{totals['actions_selected']} actions changed simulated state.",
        58,
        305,
        13.8,
        MUTED,
    )
    text(c, "Terminal outcomes", 58, 277, 14.6, NAVY, bold=True)
    outcome_items = [
        (f"{statuses['success']} success", GREEN, 196),
        (f"{statuses['action_limit']} action limit", GOLD, 370),
        (f"{statuses['recovery_failed']} recovery failed", RED, 564),
        (f"{statuses['unsupported_multiple_faults'] + statuses['unsupported_input']} unsupported", MUTED, 777),
    ]
    for label, color, x in outcome_items:
        text(c, label, x, 277, 13.8, color, bold=True)
    c.setStrokeColor(LINE)
    c.line(58, 261, 904, 261)

    success = next(row for row in records if row["case_id"] == "dns_recovery_exact_action_limit")
    failed = next(row for row in records if row["case_id"] == "wifi_all_recovery_failed")
    unsupported = next(row for row in records if row["case_id"] == "multiple_faults_unsupported")
    assert success["terminal_status"] == "success"
    assert failed["terminal_status"] == "recovery_failed"
    assert unsupported["terminal_status"] == "unsupported_multiple_faults"
    success_raw = success["raw_agent_result"]
    failed_raw = failed["raw_agent_result"]
    unsupported_raw = unsupported["raw_agent_result"]

    trace_cols = [(58, 260), (350, 260), (642, 262)]
    for x, w, label, color in [
        (trace_cols[0][0], trace_cols[0][1], "SUCCESS", GREEN),
        (trace_cols[1][0], trace_cols[1][1], "UNSUCCESSFUL", RED),
        (trace_cols[2][0], trace_cols[2][1], "UNSUPPORTED", GOLD),
    ]:
        text(c, label, x, 237, 12.7, color, bold=True)
    text(c, "DNS fallback | cost 3", 58, 215, 15.2, NAVY, bold=True)
    paragraph(
        c,
        "DNS repair failed; the agent re-observed, switched resolver, and verified success on action 2 of 2.",
        58,
        198,
        260,
        14.2,
        18,
    )
    text(c, "Wi-Fi recovery | cost 6", 350, 215, 15.2, NAVY, bold=True)
    paragraph(
        c,
        "Reconnect and reset both had injected failures. No state changed; terminal status was recovery_failed.",
        350,
        198,
        260,
        14.2,
        18,
    )
    text(c, "Two visible faults | cost 0", 642, 215, 15.2, NAVY, bold=True)
    paragraph(
        c,
        "DNS and Internet were both false. The agent took no action and returned unsupported_multiple_faults.",
        642,
        198,
        262,
        14.2,
        18,
    )
    for x in (333, 625):
        c.setStrokeColor(LINE)
        c.line(x, 145, x, 243)

    paragraph(
        c,
        "Protocol: expected diagnosis and terminal outcome were checked per trace; goal success required all five final checks. "
        "Mean cost is total fixed action cost divided by all 30 cases, including zero-action cases; validity is valid actions divided by executed actions. "
        f"Two runs were byte-identical ({'repeatable' if repeatability['identical'] else 'not repeatable'}). "
        "Synthetic costs and deterministic cases do not establish real-network reliability, student outcomes, or campus IT expense.",
        58,
        127,
        846,
        12.7,
        16,
        MUTED,
    )
    finish(c, 3)


def slide_four(c: Canvas) -> None:
    header(
        c,
        4,
        "Deployment Conditions and Limitations",
        "The evidence applies only to the evaluated offline, deterministic environment.",
    )
    left_x, left_w = 58, 406
    right_x, right_w = 514, 390
    section(c, "Evaluated conditions", left_x, 412)
    cursor = 384
    for item in [
        "Five simulated network facts, partially unknown downstream checks, and seven fixed-cost actions.",
        "Thirty scenarios cover single faults, hidden cascades, injected recovery failures, action limits, and unsupported inputs.",
        "No devices, campus infrastructure, network timing, authentication policies, or student outcomes were tested.",
        "The reported aggregate uses local logic and UCS; optional LLM action selection is outside that score.",
    ]:
        cursor = bullet(c, item, left_x, cursor, left_w, 15.1, 19, 9)

    section(c, "Limits, risks, and controls", right_x, 412)
    cursor = 384
    for item in [
        "Simultaneously visible faults stop as unsupported; task text is not interpreted as a student report.",
        "The optional LLM sends simulated facts and action choices to a configured server. Keep it off for this demo; never send credentials or student data.",
        "No fairness or accessibility study was run; the cases may not represent real devices or campus conditions.",
        "Any pilot needs campus IT approval, an action allowlist, isolated validation, human sign-off, monitoring, rollback, and privacy/security review.",
    ]:
        cursor = bullet(c, item, right_x, cursor, right_w, 15.1, 19, 9)

    c.setFillColor(PALE)
    c.roundRect(52, 68, 856, 47, 8, stroke=0, fill=1)
    text(
        c,
        "Current authority: simulated state only. No live permissions or device commands.",
        68,
        85,
        15,
        GOLD,
        bold=True,
    )
    finish(c, 4)


def slide_five(c: Canvas, summary: dict) -> None:
    header(
        c,
        5,
        "Final Recommendation",
        "Decision for the intended student-facing troubleshooting use.",
    )
    text(c, "REVISE", 58, 394, 38, TEAL, bold=True)
    paragraph(
        c,
        "Continue as an offline coursework demonstration only. Do not use it for student support or real-device actions.",
        292,
        398,
        600,
        18,
        23,
        NAVY,
    )

    left_x, left_w = 58, 405
    right_x, right_w = 518, 386
    section(c, "Evidence", left_x, 327)
    cursor = 300
    cursor = bullet(
        c,
        f"{summary['totals']['successful_cases']}/{summary['case_count']} cases reached verified connectivity ({summary['metrics']['resolution_success_rate'] * 100:.1f}%).",
        left_x,
        cursor,
        left_w,
        15.3,
        20,
        11,
    )
    cursor = bullet(
        c,
        "All 30 diagnosis and expected terminal checks matched; all 45 executed actions were valid.",
        left_x,
        cursor,
        left_w,
        15.3,
        20,
        11,
    )
    cursor = bullet(
        c,
        "In three matched baseline cases, success rose from 1/3 to 2/3 and mean synthetic cost fell from 2.33 to 1.33. The sample is small.",
        left_x,
        cursor,
        left_w,
        15.3,
        20,
        11,
    )

    section(c, "Client's next action", right_x, 327)
    cursor = 300
    cursor = bullet(
        c,
        "Keep the simulator offline and keep the optional LLM path disabled.",
        right_x,
        cursor,
        right_w,
        15.3,
        20,
        11,
    )
    cursor = bullet(
        c,
        "Add explicit handling and escalation for simultaneous faults and action limits.",
        right_x,
        cursor,
        right_w,
        15.3,
        20,
        11,
    )
    cursor = bullet(
        c,
        "With campus IT, define approved procedures and test representative, consented, de-identified cases in an isolated environment with human review.",
        right_x,
        cursor,
        right_w,
        15.3,
        20,
        11,
    )

    c.setFillColor(PALE)
    c.roundRect(52, 68, 856, 48, 8, stroke=0, fill=1)
    paragraph(
        c,
        "Reconsider deployment only after a campus IT-reviewed evaluation supports the target and privacy/security controls are in place.",
        68,
        99,
        820,
        14.8,
        18,
        GOLD,
        bold=True,
    )
    finish(c, 5)


def main() -> None:
    summary, records, repeatability, statuses = load_evidence()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    c = Canvas(str(OUTPUT), pagesize=(WIDTH, HEIGHT), pageCompression=1)
    c.setTitle("Smart Campus IT Troubleshooting Agent - Final Presentation")
    c.setAuthor("Pham Quoc Viet")
    c.setSubject("Four-minute final agent project presentation")
    c.setKeywords("CS4300, troubleshooting agent, evaluation, deployment recommendation")
    c.setCreator("ReportLab")
    c.setPageCompression(1)
    slide_one(c)
    slide_two(c)
    slide_three(c, summary, records, repeatability, statuses)
    slide_four(c)
    slide_five(c, summary)
    c.save()
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    main()
