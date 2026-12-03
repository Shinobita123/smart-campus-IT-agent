from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.section import WD_SECTION

OUT = r"tmp/pdfs/project_evaluation_accessible.docx"
NAVY = "193651"
TEAL = "007F87"
PALE = "EAF2F5"
TEXT = "203447"
MUTED = "5C6F80"

doc = Document()
sec = doc.sections[0]
sec.page_width = Inches(8.5)
sec.page_height = Inches(11)
sec.top_margin = Inches(.62)
sec.bottom_margin = Inches(.62)
sec.left_margin = Inches(.66)
sec.right_margin = Inches(.66)
sec.header_distance = Inches(.28)
sec.footer_distance = Inches(.3)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Arial"
normal.font.size = Pt(9)
normal.font.color.rgb = RGBColor.from_string(TEXT)
normal.paragraph_format.space_after = Pt(4)
normal.paragraph_format.line_spacing = 1.05
for sname, size, color in (("Title", 23, NAVY), ("Heading 1", 16, NAVY), ("Heading 2", 11, TEAL), ("Heading 3", 9.5, NAVY)):
    st = styles[sname]
    st.font.name = "Arial"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor.from_string(color)
    st.paragraph_format.keep_with_next = True
    st.paragraph_format.space_before = Pt(6 if sname != "Title" else 0)
    st.paragraph_format.space_after = Pt(4)
styles["Title"].paragraph_format.space_after = Pt(3)

# Consistent running header and a real Word page-number field.
hp = sec.header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
run = hp.add_run("U0-HW-12  |  PROJECT EVALUATION")
run.bold = True; run.font.name = "Arial"; run.font.size = Pt(8); run.font.color.rgb = RGBColor.from_string(TEAL)
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
fr = fp.add_run("Smart Campus IT Troubleshooting Agent  |  ")
fr.font.size = Pt(8); fr.font.color.rgb = RGBColor.from_string(MUTED)
field = OxmlElement("w:fldSimple"); field.set(qn("w:instr"), "PAGE")
fp._p.append(field)

def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd"); tcPr.append(shd)
    shd.set(qn("w:fill"), fill)

def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr()
    repeat = OxmlElement("w:tblHeader"); repeat.set(qn("w:val"), "true"); trPr.append(repeat)

def no_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))

def table(headers, rows, widths=None, font_size=8.2):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    t.autofit = False
    for j, h in enumerate(headers):
        c = t.rows[0].cells[j]; c.text = str(h); shade(c, NAVY)
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for p in c.paragraphs:
            p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1)
            for r in p.runs:
                r.bold = True; r.font.name = "Arial"; r.font.size = Pt(font_size); r.font.color.rgb = RGBColor(255,255,255)
    set_repeat_table_header(t.rows[0]); no_split(t.rows[0])
    for ri, values in enumerate(rows):
        row = t.add_row(); no_split(row)
        for j, value in enumerate(values):
            c = row.cells[j]; c.text = str(value); c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if ri % 2 == 0: shade(c, PALE)
            for p in c.paragraphs:
                p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1); p.paragraph_format.line_spacing = 1.0
                for r in p.runs:
                    r.font.name = "Arial"; r.font.size = Pt(font_size); r.font.color.rgb = RGBColor.from_string(TEXT)
        if widths:
            for j, w in enumerate(widths): row.cells[j].width = Inches(w)
    if widths:
        for j, w in enumerate(widths): t.columns[j].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t

def p(text="", style=None, bold_prefix=None):
    q = doc.add_paragraph(style=style)
    if bold_prefix and text.startswith(bold_prefix):
        q.add_run(bold_prefix).bold = True
        q.add_run(text[len(bold_prefix):])
    else:
        q.add_run(text)
    return q

def bullet(text):
    q = doc.add_paragraph(style="List Bullet")
    q.paragraph_format.left_indent = Inches(.18)
    q.paragraph_format.first_line_indent = Inches(-.13)
    q.paragraph_format.space_after = Pt(3)
    q.add_run(text)
    return q

# PAGE 1
p("Smart Campus IT Troubleshooting Agent", "Title")
p("U0-HW-12 | Refinement, evaluation, and provisional recommendation")
table(["Project detail", "Value"], [
    ("Author", "Quoc Viet Pham"),
    ("Repository", "https://github.com/Shinobita123/smart-campus-IT-agent"),
    ("Evaluated implementation commit", "ca8c77f23e0b8b86f8c30e597cc352866b331645 (local; not pushed)"),
    ("Evaluation run", "November 23, 2026 | Python 3.13 | offline simulator"),
], widths=[1.7, 5.45], font_size=8)
doc.add_heading("Purpose and current result", level=2)
p("This checkpoint refines the approved offline agent: propositional logic diagnoses network faults, and Uniform Cost Search (UCS) chooses recovery actions by total simulated cost. The nine-case evaluation resolves all five ordinary single-fault cases, including the added alternate DNS recovery. It also identifies explicit limits for simultaneous faults, action budget, and invalid task input.")
doc.add_heading("Evidence-driven refinement", level=2)
p("The U0-HW-11 DNS recovery case failed twice: repair_dns cost 1 and reset_network_stack cost 5 both had no simulated effect, for total cost 6 and no resolution. Based on that evidence, U0-HW-12 adds switch_dns_server, an independent simulated DNS recovery action costing 2. UCS can select it after the original repair fails and before the more expensive reset.")
table(["Action", "Cost", "Simulated effect"], [
    ("repair_dns", "1", "Set DNS working"),
    ("switch_dns_server", "2", "Set DNS working through an alternate resolver"),
    ("reset_network_stack", "5", "Reset local network facts; does not restore upstream Internet"),
], widths=[2.0, .7, 4.45], font_size=8)
doc.add_heading("Implemented path", level=2)
table(["Component", "Role in this evaluation"], [
    ("Environment", "Deterministic simulator supplies percepts, action availability, costs, and state effects."),
    ("Diagnosis", "Rules classify five single faults; simultaneous faults return an explicit unsupported status."),
    ("Planner", "UCS searches allowed action effects and selects a minimum-cost plan for the diagnosed fault."),
    ("Agent loop", "Executes one action, records it, observes again, and replans after success or failure."),
    ("Verification", "Checks all five connectivity facts and returns a terminal status."),
], widths=[1.35, 5.8], font_size=8)
p("No LLM or live service is used. Scenario labels are evaluator-only; decisions consume percepts and available actions.")

# PAGE 2
doc.add_page_break()
doc.add_heading("Evaluation setup and results", level=1)
p("Run from the repository root. These are the exact setup, test, representative run, and evaluation commands.")
table(["Purpose", "Exact command"], [
    ("Setup", "python -m venv .venv"),
    ("Tests", r".\.venv\Scripts\python.exe -m unittest discover -s tests -v"),
    ("Representative run", r".\.venv\Scripts\python.exe -m smart_campus_agent run --case data/cases/dns_success.json"),
    ("Evaluation", r".\.venv\Scripts\python.exe -m smart_campus_agent evaluate --cases data/cases/u12_evaluation.json --output results/u12_evaluation.json --summary results/u12_evaluation_summary.json --compare results/u0_baseline.json"),
], widths=[1.25, 5.9], font_size=7.4)
p("The test command passed 22 deterministic tests. The manifest retains nine exact inputs. results/u12_evaluation.json preserves every raw result and full execution trace.")
doc.add_heading("Per-case outcomes", level=2)
table(["Case", "Terminal status", "Goal", "Actions and cost"], [
    ("DNS success", "success", "Yes", "repair_dns / 1"),
    ("Wi-Fi success", "success", "Yes", "reconnect_wifi / 1"),
    ("DHCP success", "success", "Yes", "renew_dhcp / 1"),
    ("Gateway success", "success", "Yes", "restore_gateway / 2"),
    ("Internet success", "success", "Yes", "restore_internet / 4"),
    ("DNS alternate recovery", "success", "Yes", "repair_dns; switch_dns_server / 3"),
    ("Multiple faults", "unsupported_multiple_faults", "No", "none / 0"),
    ("Wi-Fi + DHCP, one-action limit", "action_limit", "No", "reconnect_wifi / 1"),
    ("Empty task", "unsupported_input", "No", "none / 0"),
], widths=[2.0, 2.0, .55, 2.6], font_size=7.5)
doc.add_heading("Aggregate measures", level=2)
table(["Measure", "Result", "Direction and definition"], [
    ("Diagnostic accuracy", "9/9 = 100%", "Higher. Correct first diagnosis or expected boundary label / all cases."),
    ("Resolution success", "6/9 = 66.7%", "Higher. Verified connectivity goal met / all cases."),
    ("Valid action rate", "8/8 = 100%", "Higher. Permitted executed actions / all actions executed."),
    ("Action effectiveness", "7/8 = 87.5%", "Higher. Actions that changed simulator state / all executed actions."),
    ("Mean action cost", "13/9 = 1.44", "Lower when success is maintained. Total assigned cost / all cases, including zero-action cases."),
    ("Verification accuracy", "9/9 = 100%", "Higher. Final check agrees with expected case outcome / all cases."),
    ("Mean actions / case", "8/9 = 0.89", "Lower is more efficient when success is maintained."),
    ("Mean UCS states expanded", "8/9 = 0.89", "Lower means less search effort for comparable tasks."),
], widths=[1.6, 1.15, 4.4], font_size=7.3)

# PAGE 3
doc.add_page_break()
doc.add_heading("Baseline comparison and examples", level=1)
doc.add_heading("Paired comparison", level=2)
p("Three cases share exactly the same task text, initial environment state, injected failures, and action budget as U0-HW-11. Only the revised action catalog changes. For the DNS recovery case, the revised evaluator expects success because switch_dns_server is now available.")
table(["Measure on paired cases", "U0-HW-11", "U0-HW-12", "Change"], [
    ("Diagnostic accuracy", "3/3 (100%)", "3/3 (100%)", "No change"),
    ("Resolution success", "1/3 (33.3%)", "2/3 (66.7%)", "+33.3 percentage points"),
    ("Valid action rate", "3/3 (100%)", "3/3 (100%)", "No change"),
    ("Action effectiveness", "1/3 (33.3%)", "2/3 (66.7%)", "+33.3 percentage points"),
    ("Mean action cost / case", "7/3 (2.33)", "4/3 (1.33)", "-1.00 units (-42.9%)"),
], widths=[2.2, 1.35, 1.35, 2.25], font_size=7.7)
table(["Paired case", "U0 result", "Revised result"], [
    ("DNS success", "success; cost 1", "success; cost 1"),
    ("DNS recovery failure", "recovery_failed; cost 6", "success; cost 3"),
    ("Multiple faults", "unsupported; cost 0", "unsupported; cost 0"),
], widths=[2.0, 2.55, 2.6], font_size=8)
doc.add_heading("Representative execution evidence", level=2)
doc.add_heading("Successful: ordinary DNS repair", level=3)
p("Percepts showed DNS=false and gateway=true. UCS compared repair_dns (1), switch_dns_server (2), and reset_network_stack (5), then selected repair_dns. The simulator changed DNS to true; final verification passed. Cost 1.")
doc.add_heading("Successful: revised fallback", level=3)
p("On the paired input, repair_dns cost 1 failed. The agent re-observed; UCS selected switch_dns_server cost 2 ahead of reset_network_stack cost 5. DNS changed to true and verification passed. Total cost 3.")
doc.add_heading("Limited: action budget", level=3)
p("Wi-Fi was down and the IP fact was initially unobservable. The agent reconnected Wi-Fi at cost 1, then observed valid_ip=false. With max_actions=1 it stopped as action_limit; verification failed.")
doc.add_heading("Unsupported: simultaneous faults", level=3)
p("With DNS=false and Internet=false while gateway=true, the logic rules returned multiple_faults. The agent executed zero actions and terminated as unsupported_multiple_faults; verification correctly remained false.")
p("Full traces: results/u12_evaluation.json. U0 traces: results/u0_baseline.json. Evaluation inputs: data/cases/u12_evaluation.json and its nine case files.")

# PAGE 4
doc.add_page_break()
doc.add_heading("Interpretation and final-completion plan", level=1)
doc.add_heading("Variation and limitations", level=2)
bullet("The simulator is deterministic and offline. The evaluation was run twice; both raw result hashes and summary hashes were identical. No run-to-run randomness was observed. This does not measure variation in real networks.")
bullet("The nine-case sample has one ordinary case per supported fault category. Three paired cases enable a direct U0 comparison, but the broader nine-case metrics are not directly comparable to a nine-case U0 baseline.")
bullet("Injected recovery failures and action costs are synthetic. A valid action can fail to change state; that is why action effectiveness is reported separately from valid action rate.")
bullet("Simultaneous faults remain unsupported. The action-limit case and empty-task case deliberately do not meet the success condition. No campus service or real device was tested.")
doc.add_heading("Provisional recommendation evidence", level=2)
table(["Option", "Current evidence"], [
    ("Use within a defined scope", "Suitable as an offline coursework demonstration: all five single-fault examples succeeded, and repeated evaluation outputs were identical."),
    ("Revise before broader use", "Recommended before student-facing use: overall resolution is 6/9, the boundary cases remain unresolved, and each fault category has only one ordinary evaluation case."),
    ("Do not use for real student support", "A real deployment is not supported: recovery actions only change simulated state, and no real-network validation or device-safety testing exists."),
], widths=[2.1, 5.05], font_size=7.8)
p("Provisional assessment: revise before any student-facing use. Use is limited to the offline demonstration until broader evaluation and real-environment validation exist.")
doc.add_heading("Final-completion plan through December 3", level=2)
p("Thanksgiving week has no project submission. Use that time for any final implementation and evaluation work, then reserve the remaining time for documentation, the final report, and presentation preparation.")
table(["Priority", "Remaining work"], [
    ("1", "Expand to 15 cases: three per fault category, with varied symptoms and recovery-failure conditions."),
    ("2", "Compare diagnosis, resolution, action effectiveness, cost, and search effort by category; investigate missed diagnosis or failed recovery."),
    ("3", "Keep simultaneous-fault handling explicitly unsupported unless a tested rule and plan are added."),
    ("4", "Update the final report and presentation with the 15-case evidence and choose the final U0-HW-13 recommendation."),
], widths=[.8, 6.35], font_size=8)
p("Source evidence is retained in the repository: U0 baseline JSON array and summary; nine U0-HW-12 case inputs; revised JSON array and summary; repeatability hashes; source code and 22 tests.")

doc.core_properties.title = "Smart Campus IT Troubleshooting Agent - Project Evaluation"
doc.core_properties.subject = "U0-HW-12 refinement and repeatable evaluation"
doc.core_properties.author = "Quoc Viet Pham"
doc.core_properties.keywords = "U0-HW-12, propositional logic, Uniform Cost Search, evaluation"
doc.save(OUT)
print(OUT)
