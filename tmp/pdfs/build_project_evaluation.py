from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import (
    PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle, KeepTogether
)

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "output" / "pdf" / "pham-quoc-viet-project-evaluation.pdf"
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

NAVY = colors.HexColor("#17324D")
TEAL = colors.HexColor("#167D83")
PALE = colors.HexColor("#EAF2F6")
PALE_GREEN = colors.HexColor("#E9F5F1")
PALE_AMBER = colors.HexColor("#F8F1E6")
INK = colors.HexColor("#243746")
MUTED = colors.HexColor("#5B6B78")
LINE = colors.HexColor("#CFD9E0")
WHITE = colors.white

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="TitleCustom", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=23, leading=27, textColor=NAVY, alignment=TA_LEFT, spaceAfter=5))
styles.add(ParagraphStyle(name="DeckCustom", parent=styles["Normal"], fontName="Helvetica", fontSize=9.4, leading=13, textColor=MUTED, spaceAfter=8))
styles.add(ParagraphStyle(name="SectionCustom", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=14, leading=17, textColor=NAVY, spaceBefore=4, spaceAfter=6, keepWithNext=True))
styles.add(ParagraphStyle(name="SubsectionCustom", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=10, leading=12, textColor=TEAL, spaceBefore=6, spaceAfter=3, keepWithNext=True))
styles.add(ParagraphStyle(name="BodyCustom", parent=styles["BodyText"], fontName="Helvetica", fontSize=8.2, leading=11, textColor=INK, spaceAfter=4))
styles.add(ParagraphStyle(name="SmallCustom", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.2, leading=9.2, textColor=MUTED, spaceAfter=3))
styles.add(ParagraphStyle(name="TableCustom", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.1, leading=9, textColor=INK))
styles.add(ParagraphStyle(name="TableHeadCustom", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=7.1, leading=9, textColor=WHITE))
styles.add(ParagraphStyle(name="MetaLabelCustom", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=7.0, leading=8.5, textColor=MUTED))
styles.add(ParagraphStyle(name="MetaValueCustom", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.8, leading=9.5, textColor=INK))
styles.add(ParagraphStyle(name="CodeCustom", parent=styles["Code"], fontName="Courier", fontSize=6.2, leading=8, textColor=INK, backColor=PALE, borderColor=LINE, borderWidth=0.35, borderPadding=4, splitLongWords=True, spaceAfter=2))
styles.add(ParagraphStyle(name="TraceCustom", parent=styles["Code"], fontName="Courier", fontSize=6.8, leading=9, textColor=INK, backColor=PALE, borderColor=LINE, borderWidth=0.35, borderPadding=5, splitLongWords=True, spaceAfter=3))


def p(text, style="BodyCustom"):
    return Paragraph(escape(str(text)).replace("\n", "<br/>"), styles[style])


def code(text, style="CodeCustom"):
    return Paragraph(escape(text), styles[style])


def make_table(rows, widths, header=True, padding=4):
    table = Table(rows, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), padding),
        ("RIGHTPADDING", (0, 0), (-1, -1), padding),
        ("TOPPADDING", (0, 0), (-1, -1), padding),
        ("BOTTOMPADDING", (0, 0), (-1, -1), padding),
        ("GRID", (0, 0), (-1, -1), 0.4, LINE),
    ]
    if header:
        commands.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
        if len(rows) > 1:
            commands.append(("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PALE]))
    else:
        commands.append(("BACKGROUND", (0, 0), (-1, -1), PALE))
    table.setStyle(TableStyle(commands))
    return table


def header_footer(canvas, doc):
    labels = {
        1: "Project and refinement",
        2: "Evaluation and results",
        3: "Comparison and traces",
        4: "Limitations and completion plan",
    }
    canvas.saveState()
    width, height = letter
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.45)
    canvas.line(doc.leftMargin, height - 0.42 * inch, width - doc.rightMargin, height - 0.42 * inch)
    canvas.setFont("Helvetica-Bold", 7)
    canvas.setFillColor(TEAL)
    canvas.drawString(doc.leftMargin, height - 0.33 * inch, "U0-HW-12  |  PROJECT EVALUATION")
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(MUTED)
    canvas.drawString(doc.leftMargin, 0.32 * inch, labels.get(doc.page, "Project evaluation"))
    canvas.drawRightString(width - doc.rightMargin, 0.32 * inch, str(doc.page))
    bookmark = f"section_{doc.page}"
    canvas.bookmarkPage(bookmark)
    canvas.addOutlineEntry(labels.get(doc.page, "Project evaluation"), bookmark, level=0, closed=False)
    canvas.restoreState()


doc = SimpleDocTemplate(
    str(OUTPUT), pagesize=letter,
    leftMargin=0.56 * inch, rightMargin=0.56 * inch,
    topMargin=0.60 * inch, bottomMargin=0.54 * inch,
    title="Smart Campus IT Troubleshooting Agent - Project Evaluation",
    author="Quoc Viet Pham",
    subject="U0-HW-12 refinement and repeatable evaluation",
    keywords="U0-HW-12, propositional logic, Uniform Cost Search, evaluation",
)
story = []

# Page 1 - identity, evidence-driven refinement, implemented design.
story.append(p("Smart Campus IT Troubleshooting Agent", "TitleCustom"))
story.append(p("U0-HW-12 | Refinement, evaluation, and provisional recommendation", "DeckCustom"))
meta_rows = [
    [p("AUTHOR", "MetaLabelCustom"), p("Quoc Viet Pham", "MetaValueCustom")],
    [p("REPOSITORY", "MetaLabelCustom"), Paragraph('<link href="https://github.com/Shinobita123/smart-campus-IT-agent" color="#167D83">github.com/Shinobita123/smart-campus-IT-agent</link>', styles["MetaValueCustom"])],
    [p("SUBMITTED SOURCE COMMIT", "MetaLabelCustom"), p("ca8c77f23e0b8b86f8c30e597cc352866b331645 (local; not pushed)", "MetaValueCustom")],
    [p("EVALUATION RUN", "MetaLabelCustom"), p("November 23, 2026 | Python 3.13 | offline simulator", "MetaValueCustom")],
]
meta = Table(meta_rows, colWidths=[1.6 * inch, 5.7 * inch])
meta.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), PALE), ("BOX", (0, 0), (-1, -1), 0.5, LINE),
    ("INNERGRID", (0, 0), (-1, -1), 0.35, LINE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
]))
story.append(meta)
story.append(Spacer(1, 8))
story.append(p("Purpose and current result", "SectionCustom"))
story.append(p("This checkpoint refines the approved offline agent: propositional logic diagnoses network faults, and UCS chooses recovery actions by total simulated cost. The nine-case evaluation resolves all five ordinary single-fault cases, including the added alternate DNS recovery. It also identifies explicit limits for simultaneous faults, action budget, and invalid task input."))
story.append(p("Evidence-driven refinement", "SectionCustom"))
story.append(p("The U0-HW-11 DNS recovery case failed twice: repair_dns cost 1 and reset_network_stack cost 5 both had no simulated effect, for total cost 6 and no resolution. Based on that evidence, U0-HW-12 adds switch_dns_server, an independent simulated DNS recovery action costing 2. UCS can select it after the original repair fails and before the more expensive reset."))
action_rows = [[p("Action", "TableHeadCustom"), p("Cost", "TableHeadCustom"), p("Simulated effect", "TableHeadCustom")]]
for row in [
    ("repair_dns", "1", "Set DNS working"),
    ("switch_dns_server", "2", "Set DNS working through an alternate resolver"),
    ("reset_network_stack", "5", "Reset local network facts; does not restore upstream Internet"),
]:
    action_rows.append([p(cell, "TableCustom") for cell in row])
story.append(make_table(action_rows, [1.45 * inch, 0.55 * inch, 5.3 * inch], padding=3))
story.append(p("Implemented path", "SectionCustom"))
path_rows = [[p("Component", "TableHeadCustom"), p("Role in this evaluation", "TableHeadCustom")]]
for row in [
    ("Environment", "Deterministic simulator supplies percepts, action availability, costs, and state effects."),
    ("Diagnosis", "Rules classify five single faults; simultaneous faults return an explicit unsupported status."),
    ("Planner", "UCS searches allowed action effects and selects a minimum-cost plan for the diagnosed fault."),
    ("Agent loop", "Executes one action, records it, observes again, and replans after success or failure."),
    ("Verification", "Checks all five connectivity facts and returns a terminal status."),
]:
    path_rows.append([p(row[0], "TableCustom"), p(row[1], "TableCustom")])
story.append(make_table(path_rows, [1.45 * inch, 5.85 * inch], padding=3))
story.append(p("No LLM or live service is used. Scenario labels are evaluator-only; decisions consume percepts and available actions.", "SmallCustom"))

story.append(PageBreak())

# Page 2 - exact commands, full per-case outcomes, metric summary.
story.append(p("Evaluation setup and results", "SectionCustom"))
story.append(p("Run from the repository root. These are the exact setup, test, representative run, and evaluation commands."))
command_rows = [[p("Purpose", "TableHeadCustom"), p("Exact command", "TableHeadCustom")]]
commands = [
    ("Setup", "python -m venv .venv"),
    ("Tests", ".\\.venv\\Scripts\\python.exe -m unittest discover -s tests -v"),
    ("Representative run", ".\\.venv\\Scripts\\python.exe -m smart_campus_agent run --case data/cases/dns_success.json"),
    ("Evaluation", ".\\.venv\\Scripts\\python.exe -m smart_campus_agent evaluate --cases data/cases/u12_evaluation.json --output results/u12_evaluation.json --summary results/u12_evaluation_summary.json --compare results/u0_baseline.json"),
]
for label, command in commands:
    command_rows.append([p(label, "TableCustom"), code(command)])
story.append(make_table(command_rows, [1.05 * inch, 6.25 * inch], padding=3))
story.append(p("The test command passed 22 deterministic tests. The manifest retains nine exact inputs. `results/u12_evaluation.json` preserves every raw result and full execution trace.", "SmallCustom"))
story.append(p("Per-case outcomes", "SubsectionCustom"))
case_rows = [[p("Case", "TableHeadCustom"), p("Terminal status", "TableHeadCustom"), p("Goal", "TableHeadCustom"), p("Actions and cost", "TableHeadCustom")]]
case_data = [
    ("DNS success", "success", "Yes", "repair_dns / 1"),
    ("Wi-Fi success", "success", "Yes", "reconnect_wifi / 1"),
    ("DHCP success", "success", "Yes", "renew_dhcp / 1"),
    ("Gateway success", "success", "Yes", "restore_gateway / 2"),
    ("Internet success", "success", "Yes", "restore_internet / 4"),
    ("DNS alternate recovery", "success", "Yes", "repair_dns; switch_dns_server / 3"),
    ("Multiple faults", "unsupported_multiple_faults", "No", "none / 0"),
    ("Wi-Fi + DHCP, one-action limit", "action_limit", "No", "reconnect_wifi / 1"),
    ("Empty task", "unsupported_input", "No", "none / 0"),
]
for row in case_data:
    case_rows.append([p(cell, "TableCustom") for cell in row])
story.append(make_table(case_rows, [1.55 * inch, 2.15 * inch, 0.55 * inch, 3.05 * inch], padding=3))
story.append(Spacer(1, 5))
story.append(p("Aggregate measures", "SubsectionCustom"))
metric_rows = [[p("Measure", "TableHeadCustom"), p("Result", "TableHeadCustom"), p("Direction and definition", "TableHeadCustom")]]
metric_data = [
    ("Diagnostic accuracy", "9/9 = 100%", "Higher. Correct first diagnosis or expected boundary label / all cases."),
    ("Resolution success", "6/9 = 66.7%", "Higher. Verified connectivity goal met / all cases."),
    ("Valid action rate", "8/8 = 100%", "Higher. Permitted executed actions / all actions executed."),
    ("Action effectiveness", "7/8 = 87.5%", "Higher. Actions that changed simulator state / all executed actions."),
    ("Mean action cost", "13/9 = 1.44", "Lower when success is maintained. Total assigned cost / all cases, including zero-action cases."),
    ("Verification accuracy", "9/9 = 100%", "Higher. Final check agrees with expected case outcome / all cases."),
    ("Mean actions / case", "8/9 = 0.89", "Lower is more efficient when success is maintained."),
    ("Mean UCS states expanded", "8/9 = 0.89", "Lower means less search effort for comparable tasks."),
]
for row in metric_data:
    metric_rows.append([p(cell, "TableCustom") for cell in row])
story.append(make_table(metric_rows, [1.45 * inch, 1.05 * inch, 4.8 * inch], padding=2.5))

story.append(PageBreak())

# Page 3 - paired comparison and representative trace evidence.
story.append(p("Baseline comparison and examples", "SectionCustom"))
story.append(p("Paired comparison", "SubsectionCustom"))
story.append(p("Three cases share exactly the same task text, initial environment state, injected failures, and action budget as U0-HW-11. Only the revised action catalog changes. For the DNS recovery case, the revised evaluator expects success because switch_dns_server is now available."))
pair_rows = [[p("Measure on paired cases", "TableHeadCustom"), p("U0-HW-11", "TableHeadCustom"), p("U0-HW-12", "TableHeadCustom"), p("Change", "TableHeadCustom")]]
for row in [
    ("Diagnostic accuracy", "3/3 (100%)", "3/3 (100%)", "No change"),
    ("Resolution success", "1/3 (33.3%)", "2/3 (66.7%)", "+33.3 percentage points"),
    ("Valid action rate", "3/3 (100%)", "3/3 (100%)", "No change"),
    ("Action effectiveness", "1/3 (33.3%)", "2/3 (66.7%)", "+33.3 percentage points"),
    ("Mean action cost / case", "7/3 (2.33)", "4/3 (1.33)", "-1.00 units (-42.9%)"),
]:
    pair_rows.append([p(cell, "TableCustom") for cell in row])
story.append(make_table(pair_rows, [1.75 * inch, 1.25 * inch, 1.25 * inch, 3.05 * inch], padding=3))
story.append(Spacer(1, 5))
per_case_rows = [[p("Paired case", "TableHeadCustom"), p("U0 result", "TableHeadCustom"), p("Revised result", "TableHeadCustom")]]
per_case = [
    ("DNS success", "success; cost 1", "success; cost 1"),
    ("DNS recovery failure", "recovery_failed; cost 6", "success; cost 3"),
    ("Multiple faults", "unsupported; cost 0", "unsupported; cost 0"),
]
for row in per_case:
    per_case_rows.append([p(cell, "TableCustom") for cell in row])
story.append(make_table(per_case_rows, [1.75 * inch, 2.65 * inch, 2.9 * inch], padding=3))
story.append(p("Representative execution evidence", "SubsectionCustom"))
evidence = [
    ("Successful: ordinary DNS repair", "Percepts showed DNS=false and gateway=true. UCS compared repair_dns (1), switch_dns_server (2), and reset_network_stack (5), then selected repair_dns. The simulator changed DNS to true; final verification passed. Cost 1.", PALE_GREEN),
    ("Successful: revised fallback", "On the paired input, repair_dns cost 1 failed. The agent re-observed; UCS selected switch_dns_server cost 2 ahead of reset_network_stack cost 5. DNS changed to true and verification passed. Total cost 3.", PALE_GREEN),
    ("Limited: action budget", "Wi-Fi was down and the IP fact was initially unobservable. The agent reconnected Wi-Fi at cost 1, then observed valid_ip=false. With max_actions=1 it stopped as action_limit; verification failed.", PALE_AMBER),
    ("Unsupported: simultaneous faults", "With DNS=false and Internet=false while gateway=true, the logic rules returned multiple_faults. The agent executed zero actions and terminated as unsupported_multiple_faults; verification correctly remained false.", PALE_AMBER),
]
for title, detail, background in evidence:
    box = Table([[p(title, "SubsectionCustom")], [p(detail, "TableCustom")]], colWidths=[7.3 * inch])
    box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), background), ("BOX", (0, 0), (-1, -1), 0.4, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(KeepTogether([box, Spacer(1, 4)]))
story.append(p("Full traces: results/u12_evaluation.json. U0 traces: results/u0_baseline.json. Evaluation inputs: data/cases/u12_evaluation.json and its nine case files.", "SmallCustom"))

story.append(PageBreak())

# Page 4 - variation, limitations, provisional choices and plan.
story.append(p("Interpretation and final-completion plan", "SectionCustom"))
story.append(p("Variation and limitations", "SubsectionCustom"))
for item in [
    "The simulator is deterministic and offline. The evaluation was run twice; both raw result hashes and summary hashes were identical. No run-to-run randomness was observed. This does not measure variation in real networks.",
    "The nine-case sample has one ordinary case per supported fault category. Three paired cases enable a direct U0 comparison, but the broader nine-case metrics are not directly comparable to a nine-case U0 baseline.",
    "Injected recovery failures and action costs are synthetic. A valid action can fail to change state; that is why action effectiveness is reported separately from valid action rate.",
    "Simultaneous faults remain unsupported. The action-limit case and empty-task case deliberately do not meet the success condition. No campus service or real device was tested.",
]:
    story.append(p("- " + item, "BodyCustom"))
story.append(p("Provisional recommendation evidence", "SubsectionCustom"))
rec_rows = [[p("Option", "TableHeadCustom"), p("Current evidence", "TableHeadCustom")]]
for row in [
    ("Use within a defined scope", "Suitable as an offline coursework demonstration: all five single-fault examples succeeded, and repeated evaluation outputs were identical."),
    ("Revise before broader use", "Recommended before student-facing use: overall resolution is 6/9, the boundary cases remain unresolved, and each fault category has only one ordinary evaluation case."),
    ("Do not use for real student support", "A real deployment is not supported: recovery actions only change simulated state, and no real-network validation or device-safety testing exists."),
]:
    rec_rows.append([p(row[0], "TableCustom"), p(row[1], "TableCustom")])
story.append(make_table(rec_rows, [2.0 * inch, 5.3 * inch], padding=4))
story.append(p("Provisional assessment: revise before any student-facing use. Use is limited to the offline demonstration until broader evaluation and real-environment validation exist.", "BodyCustom"))
story.append(p("Final-completion plan through December 3", "SubsectionCustom"))
story.append(p("Thanksgiving week has no project submission. Use that time for any final implementation and evaluation work, then reserve the remaining time for documentation, the final report, and presentation preparation."))
plan_rows = [[p("Priority", "TableHeadCustom"), p("Remaining work", "TableHeadCustom")]]
for row in [
    ("1", "Expand to 15 cases: three per fault category, with varied symptoms and recovery-failure conditions."),
    ("2", "Compare diagnosis, resolution, action effectiveness, cost, and search effort by category; investigate any missed diagnosis or failed recovery."),
    ("3", "Keep simultaneous-fault handling explicitly unsupported unless a tested rule and plan are added."),
    ("4", "Update the final report and presentation with the 15-case evidence and choose the final U0-HW-13 recommendation."),
]:
    plan_rows.append([p(row[0], "TableCustom"), p(row[1], "TableCustom")])
story.append(make_table(plan_rows, [0.7 * inch, 6.6 * inch], padding=4))
story.append(p("Source evidence is retained in the repository: U0 baseline JSON array and summary; nine U0-HW-12 case inputs; revised JSON array and summary; repeatability hashes; source code and 22 tests.", "SmallCustom"))


def build():
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)


build()
print(OUTPUT)
print(f"bytes={OUTPUT.stat().st_size}")
