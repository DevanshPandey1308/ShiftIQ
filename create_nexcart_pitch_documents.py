from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

OUT = Path(r"C:\Users\Devansh Pandey\Downloads\ShiftIQ\output")
DOCX = OUT / "NexCart_Pitch_Video_Script_Swati_Pathak.docx"
PDF_DIR = OUT / "pdf"
PDF = PDF_DIR / "NexCart_Pitch_Video_Script_Swati_Pathak.pdf"

def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)

def borders(cell, color="D9D9D9"):
    tcPr = cell._tc.get_or_add_tcPr()
    borders_el = tcPr.first_child_found_in("w:tcBorders")
    if borders_el is None:
        borders_el = OxmlElement("w:tcBorders")
        tcPr.append(borders_el)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = "w:" + edge
        el = borders_el.find(qn(tag))
        if el is None:
            el = OxmlElement(tag)
            borders_el.append(el)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "6")
        el.set(qn("w:color"), color)

def no_split(row):
    trPr = row._tr.get_or_add_trPr()
    node = OxmlElement("w:cantSplit")
    trPr.append(node)

def add_text(cell, value, bold=False, size=9.3, color=None):
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.05
    r = p.add_run(value)
    r.bold = bold
    r.font.name = "Arial"
    r.font.size = Pt(size)
    if color:
        r.font.color.rgb = RGBColor(*color)

def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.08
    r = p.add_run(text)
    r.font.name = "Arial"
    r.font.size = Pt(10.5)
    return p

def para(doc, text, bold_lead=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.1
    if bold_lead and text.startswith(bold_lead):
        r = p.add_run(bold_lead)
        r.bold = True
        r.font.name = "Arial"
        r.font.size = Pt(10.5)
        rest = p.add_run(text[len(bold_lead):])
        rest.font.name = "Arial"
        rest.font.size = Pt(10.5)
    else:
        r = p.add_run(text)
        r.font.name = "Arial"
        r.font.size = Pt(10.5)
    return p

def heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.style = f"Heading {level}"
    p.paragraph_format.space_before = Pt(13 if level == 1 else 9)
    p.paragraph_format.space_after = Pt(5)
    r = p.add_run(text)
    r.font.name = "Arial"
    r.font.color.rgb = RGBColor(0, 0, 0)
    r.font.size = Pt(15 if level == 1 else 12)
    return p

def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("Page ")
    run.font.name = "Arial"
    run.font.size = Pt(9)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    paragraph._p.append(fld)

def esc(value):
    return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def build_pdf(rows):
    PDF_DIR.mkdir(exist_ok=True)
    font_path = r"C:\Windows\Fonts\arial.ttf"
    font_bold_path = r"C:\Windows\Fonts\arialbd.ttf"
    pdfmetrics.registerFont(TTFont("Arial", font_path))
    pdfmetrics.registerFont(TTFont("Arial-Bold", font_bold_path))
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleCustom", parent=styles["Title"], fontName="Arial-Bold", fontSize=24, leading=29, alignment=TA_CENTER, textColor=colors.black, spaceAfter=6)
    sub_style = ParagraphStyle("SubCustom", parent=styles["Normal"], fontName="Arial", fontSize=10.5, leading=14, alignment=TA_CENTER, spaceAfter=16)
    head_style = ParagraphStyle("HeadCustom", parent=styles["Heading1"], fontName="Arial-Bold", fontSize=15, leading=19, textColor=colors.black, spaceBefore=13, spaceAfter=6)
    body = ParagraphStyle("BodyCustom", parent=styles["Normal"], fontName="Arial", fontSize=10.25, leading=14, spaceAfter=6)
    bullet_style = ParagraphStyle("BulletCustom", parent=body, leftIndent=16, firstLineIndent=-8, bulletIndent=8, spaceAfter=4)
    cell = ParagraphStyle("CellCustom", parent=styles["Normal"], fontName="Arial", fontSize=8.5, leading=10.5)
    cell_bold = ParagraphStyle("CellBold", parent=cell, fontName="Arial-Bold")
    header_cell = ParagraphStyle("HeaderCell", parent=cell, fontName="Arial-Bold", textColor=colors.white, fontSize=9)
    story = [Paragraph("NexCart Pitch Video Script", title_style), Paragraph("Razorpay Buildathon Track 03 AI Revenue Recovery", sub_style)]
    story += [Paragraph("Greeting", head_style), Paragraph("Hello everyone, I am Swati Pathak, and I am excited to present NexCart, our AI-assisted revenue recovery solution for Razorpay Buildathon Track 03.", body)]
    story += [Paragraph("Best Recording Flow", head_style), Paragraph("Start with the customer. It creates the problem emotionally and makes the admin dashboard’s recovery result meaningful.", body), Paragraph("Use two browser profiles/windows:", body)]
    for item in ["Window 1: customer", "Window 2: admin", "Keep the customer’s order-details tab ready for the return journey."]:
        story.append(Paragraph("• " + esc(item), bullet_style))
    story.append(Paragraph("For a real end-to-end demo, make sure Razorpay Test Mode credentials and the signed Razorpay webhook are configured. Trigger a genuine payment.failed event—do not simply close the checkout modal, because cancellation is treated differently from a failure.", body))
    story.append(Paragraph("Five Minute Pitch Script", head_style))
    data = [[Paragraph("Time", header_cell), Paragraph("Screen to show", header_cell), Paragraph("What to say", header_cell)]]
    for time, screen, speech in rows:
        data.append([Paragraph(esc(time), cell_bold), Paragraph(esc(screen), cell), Paragraph(esc(speech), cell)])
    table = Table(data, colWidths=[0.78*inch, 1.9*inch, 4.62*inch], repeatRows=1, hAlign="CENTER")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1F2937")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#D9D9D9")),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("LEFTPADDING", (0,0), (-1,-1), 5), ("RIGHTPADDING", (0,0), (-1,-1), 5),
        ("TOPPADDING", (0,0), (-1,-1), 5), ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#F6F8FA")]),
    ]))
    story.append(table)
    sections = [
        ("What to Emphasize to Judges", [
            "Customer journey first; admin recovery second; customer completion third; metrics last.",
            "The value is not “AI predicts something.” The value is a closed, measured recovery loop.",
            "Say “AI recommends; deterministic backend code validates and executes.”",
            "Show the audit trail clearly. This directly addresses Track 03’s compliance and traceability bar.",
            "Point out that simulated cases are visibly separated from real ones and excluded from real recovered-revenue metrics.",
        ]),
        ("Architecture You Should Understand for Questions", [
            "Frontend: React 19, Vite, React Router, Axios, Tailwind.",
            "Backend: Java 21, Spring Boot 3.5, Spring Security, JPA/Hibernate, MapStruct, MySQL.",
            "Security: JWT authentication, BCrypt passwords, customer/admin route protection.",
            "Payments: Razorpay Test Mode, server-side payment-signature verification, signature-verified Razorpay webhooks.",
            "Architecture: modular monolith—not microservices. Core e-commerce and RecoverAI share the database and security layer.",
            "Customer features: catalog, filters/search, brands/categories, cart, wishlist, addresses, coupons, checkout, payment tracking, orders, reviews, profile.",
            "Admin capabilities: catalog, category, brand, coupon, user, order, payment, address, and review management APIs; the visible admin workspace focuses especially on catalog operations and RecoverAI.",
            "RecoverAI persists three linked records: RecoveryCase, RecoveryAction, and RecoveryAuditLog.",
        ]),
        ("Two Practical Demo Notes", [
            "/admin is the actual admin destination; it includes the RecoverAI panel beneath store management. The separate /admin/recovery route currently redirects back to /admin.",
            "If the live Razorpay webhook is unreliable during recording, use the built-in “Run simulation” only as a backup. Be explicit that simulation creates no real Razorpay transaction and does not count toward real recovered revenue. The strongest video is the real customer failure - admin link - customer payment - recovered metric flow.",
        ]),
    ]
    for section_title, items in sections:
        story.append(Paragraph(section_title, head_style))
        for item in items:
            story.append(Paragraph("• " + esc(item), bullet_style))
    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Arial", 9)
        canvas.drawCentredString(letter[0]/2, 0.38*inch, f"Page {doc.page}")
        canvas.restoreState()
    SimpleDocTemplate(str(PDF), pagesize=letter, rightMargin=0.7*inch, leftMargin=0.7*inch, topMargin=0.65*inch, bottomMargin=0.65*inch).build(story, onFirstPage=footer, onLaterPages=footer)

def main():
    OUT.mkdir(exist_ok=True)
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)
    styles = doc.styles
    styles["Normal"].font.name = "Arial"
    styles["Normal"].font.size = Pt(10.5)
    footer = section.footer.paragraphs[0]
    add_page_number(footer)

    title = doc.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(6)
    r = title.add_run("NexCart Pitch Video Script")
    r.font.name = "Arial"
    r.font.size = Pt(24)
    r.font.color.rgb = RGBColor(0, 0, 0)
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(16)
    r = subtitle.add_run("Razorpay Buildathon Track 03 AI Revenue Recovery")
    r.italic = True
    r.font.name = "Arial"
    r.font.size = Pt(11)

    heading(doc, "Greeting", 1)
    para(doc, "Hello everyone, I am Swati Pathak, and I am excited to present NexCart, our AI-assisted revenue recovery solution for Razorpay Buildathon Track 03.")

    heading(doc, "Best Recording Flow", 1)
    para(doc, "Start with the customer. It creates the problem emotionally and makes the admin dashboard’s recovery result meaningful.")
    para(doc, "Use two browser profiles/windows:")
    bullet(doc, "Window 1: customer")
    bullet(doc, "Window 2: admin")
    bullet(doc, "Keep the customer’s order-details tab ready for the return journey.")
    para(doc, "For a real end-to-end demo, make sure Razorpay Test Mode credentials and the signed Razorpay webhook are configured. Trigger a genuine payment.failed event—do not simply close the checkout modal, because cancellation is treated differently from a failure.")

    heading(doc, "Five Minute Pitch Script", 1)
    rows = [
        ("0:00-0:25", "NexCart storefront / product grid", "Every failed payment is not a lost customer. Often, the customer intended to buy—but a timeout, bank issue, or payment failure breaks the journey. For an e-commerce business, these are silent revenue leaks. NexCart solves this with RecoverAI: a bounded AI-assisted revenue recovery system built for Razorpay Buildathon Track 03."),
        ("0:25-0:55", "Product page → add to cart", "NexCart is a complete electronics-commerce platform, not an isolated dashboard. Customers can discover products through categories, brands, search, filtering, and product details; save items to wishlist; manage cart and addresses; apply coupons; review products; and track their orders."),
        ("0:55-1:20", "Cart → checkout, address and coupon shown", "Here, the customer adds a product to the cart, selects a saved delivery address, optionally applies a coupon, and checks out. NexCart creates the order and opens Razorpay Test Mode securely."),
        ("1:20-1:40", "Razorpay checkout → deliberately trigger payment failure", "Now we simulate the real business problem: the payment fails. The order is still pending, and the payment failure reason is recorded. Instead of allowing this revenue to disappear, RecoverAI automatically detects it and creates a recovery case."),
        ("1:40-2:10", "Switch to admin → scroll to RecoverAI panel", "On the protected admin workspace, RecoverAI exposes the revenue-risk picture: revenue at risk, recovered revenue, recovery rate, expected recoverable revenue, and detected cases. This case appears with its order amount and the specific payment-failure reason."),
        ("2:10-2:45", "Click the recovery case detail", "RecoverAI follows five steps: detect, diagnose, decide, act, and measure. It receives a minimal recovery context—such as amount, failure reason, order state, prior recovery attempts, and whether a payment link already exists. Gemini can recommend a structured action when configured. If it is unavailable or produces an invalid result, NexCart safely switches to a deterministic fallback."),
        ("2:45-3:15", "Highlight recommendation, probability, expected recovery, confidence, source and guardrail", "Crucially, AI does not move money, modify orders, access the database directly, or bypass rules. It can only recommend a bounded action: retry payment, create a payment link, or take no action. The backend independently validates that recommendation, calculates expected recovery, and records the decision source, confidence, risk level, and guardrail outcome."),
        ("3:15-3:40", "Audit trail and then click “Execute bounded action”", "This is not an uncontrolled agent. Terminal cases cannot be retried. Recovery attempts are capped at three, payment retries at two, and duplicate pending or completed actions are blocked. Every decision and action is preserved in the audit trail. Here, the approved action is to create one secure Razorpay recovery link."),
        ("3:40-4:10", "Return to customer Order Details → recovery link", "Back on the customer side, the order now clearly explains that the original payment did not complete and presents the secure recovery payment link. The customer does not need to rebuild their cart or start the purchase journey again—they simply continue the original order."),
        ("4:10-4:30", "Open link → complete Razorpay Test Mode payment", "The customer completes payment through Razorpay. The signed payment_link.paid webhook is verified by the backend. Only then does NexCart mark the payment successful, confirm the pending order, and resolve the recovery case as recovered."),
        ("4:30-4:50", "Return admin dashboard → refresh metrics and case status", "The dashboard now shows the result: the case is recovered, the recovered amount is recorded, and real recovered revenue is updated. The system connects a failed payment to measurable revenue recovered—not just an AI suggestion."),
        ("4:50-5:00", "Architecture slide or both screens side-by-side", "NexCart combines a React and Vite frontend, Java Spring Boot backend, MySQL persistence, JWT role protection, Razorpay payments and webhooks, and RecoverAI’s safe decision layer. We do not just identify revenue at risk—we recover it with bounded actions, stopping rules, and a complete audit trail."),
    ]
    table = doc.add_table(rows=1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    widths = [Inches(0.78), Inches(1.9), Inches(4.6)]
    header = table.rows[0]
    for cell, label, width in zip(header.cells, ["Time", "Screen to show", "What to say"], widths):
        cell.width = width
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        shade(cell, "1F2937")
        borders(cell)
        add_text(cell, label, bold=True, size=9.5, color=(255,255,255))
    for i, values in enumerate(rows):
        cells = table.add_row().cells
        no_split(table.rows[-1])
        for cell, value, width in zip(cells, values, widths):
            cell.width = width
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            borders(cell)
            if i % 2:
                shade(cell, "F6F8FA")
            add_text(cell, value, bold=(cell is cells[0]), size=8.9)

    heading(doc, "What to Emphasize to Judges", 1)
    for item in [
        "Customer journey first; admin recovery second; customer completion third; metrics last.",
        "The value is not “AI predicts something.” The value is a closed, measured recovery loop.",
        "Say “AI recommends; deterministic backend code validates and executes.”",
        "Show the audit trail clearly. This directly addresses Track 03’s compliance and traceability bar.",
        "Point out that simulated cases are visibly separated from real ones and excluded from real recovered-revenue metrics.",
    ]:
        bullet(doc, item)

    heading(doc, "Architecture You Should Understand for Questions", 1)
    for item in [
        "Frontend: React 19, Vite, React Router, Axios, Tailwind.",
        "Backend: Java 21, Spring Boot 3.5, Spring Security, JPA/Hibernate, MapStruct, MySQL.",
        "Security: JWT authentication, BCrypt passwords, customer/admin route protection.",
        "Payments: Razorpay Test Mode, server-side payment-signature verification, signature-verified Razorpay webhooks.",
        "Architecture: modular monolith—not microservices. Core e-commerce and RecoverAI share the database and security layer.",
        "Customer features: catalog, filters/search, brands/categories, cart, wishlist, addresses, coupons, checkout, payment tracking, orders, reviews, profile.",
        "Admin capabilities: catalog, category, brand, coupon, user, order, payment, address, and review management APIs; the visible admin workspace focuses especially on catalog operations and RecoverAI.",
        "RecoverAI persists three linked records: RecoveryCase, RecoveryAction, and RecoveryAuditLog.",
    ]:
        bullet(doc, item)

    heading(doc, "Two Practical Demo Notes", 1)
    bullet(doc, "/admin is the actual admin destination; it includes the RecoverAI panel beneath store management. The separate /admin/recovery route currently redirects back to /admin.")
    bullet(doc, "If the live Razorpay webhook is unreliable during recording, use the built-in “Run simulation” only as a backup. Be explicit that simulation creates no real Razorpay transaction and does not count toward real recovered revenue. The strongest video is the real customer failure - admin link - customer payment - recovered metric flow.")

    doc.core_properties.author = "Swati Pathak"
    doc.core_properties.title = "NexCart Pitch Video Script"
    doc.save(DOCX)
    build_pdf(rows)
    print(DOCX)
    print(PDF)

if __name__ == "__main__":
    main()
