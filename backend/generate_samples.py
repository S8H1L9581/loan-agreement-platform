from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor, black
import os

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
styles = getSampleStyleSheet()

def make_style(name, parent='Normal', fontSize=10, bold=False, color='#1a1a1a', spaceAfter=6):
    return ParagraphStyle(
        name,
        parent=styles[parent],
        fontSize=fontSize,
        fontName='Helvetica-Bold' if bold else 'Helvetica',
        textColor=HexColor(color),
        spaceAfter=spaceAfter,
        leading=fontSize * 1.4
    )

title_style   = make_style('T', 'Title', 16, True, '#0d1b2a', 12)
h2_style      = make_style('H2', fontSize=12, bold=True, color='#1a3a5c', spaceAfter=4)
body_style    = make_style('B', fontSize=9, color='#2d2d2d', spaceAfter=4)
small_style   = make_style('S', fontSize=7, color='#555555', spaceAfter=3)
red_style     = make_style('R', fontSize=8, bold=True, color='#cc0000', spaceAfter=4)
stamp_style   = make_style('ST', fontSize=7, color='#888888', spaceAfter=2)

def hr(story):
    story.append(HRFlowable(width="100%", thickness=0.5, color=HexColor('#cccccc')))
    story.append(Spacer(1, 0.2 * cm))

def section(story, heading, *paragraphs):
    story.append(Paragraph(heading, h2_style))
    for p in paragraphs:
        story.append(Paragraph(p, body_style))
    hr(story)


# ─────────────────────────────────────────────
# SAMPLE 1: HIGH RISK — Personal Loan with multiple violations
# Expected: CRITICAL score, 5+ violations, high overcharge
# ─────────────────────────────────────────────
def generate_sample_1():
    path = os.path.join(OUTPUT_DIR, "sample_1_critical_risk.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    story = []

    story.append(Paragraph("PERSONAL LOAN AGREEMENT", title_style))
    story.append(Paragraph("QuickCash Finance Pvt. Ltd. (NBFC) — Registered under RBI", stamp_style))
    story.append(Paragraph("Agreement Date: 15th January 2025 | Ref: QCF/2025/PL/00847", stamp_style))
    story.append(Spacer(1, 0.4*cm))
    hr(story)

    section(story, "1. PARTIES TO THE AGREEMENT",
        "Lender: QuickCash Finance Pvt. Ltd., 5th Floor, Lotus Tower, Andheri East, Mumbai – 400069 (hereinafter 'Lender')",
        "Borrower: Rahul Sharma, S/O Mohan Sharma, 14B, Shanti Nagar, Pune – 411001 (hereinafter 'Borrower')"
    )

    section(story, "2. LOAN DETAILS",
        "Principal Amount: INR 5,00,000 (Rupees Five Lakhs Only)",
        "Annual Interest Rate: 24% per annum (calculated on reducing balance basis)",
        "Annual Percentage Rate (APR): Not separately disclosed. Interest shall be applied at the sole discretion of the Lender.",
        "Loan Tenure: 36 months",
        "EMI Amount: INR 19,800 per month (as determined by the Lender)",
        "Loan Disbursement: INR 4,72,500 (after deduction of processing fee and insurance)"
    )

    section(story, "3. FEES AND CHARGES",
        "Processing Fee: 3.5% of principal = INR 17,500 (deducted upfront from disbursement)",
        "GST @ 18% applicable on total loan amount including interest component: INR 21,600",
        "Documentation Charges: INR 2,500 (non-refundable)",
        "Insurance Premium: INR 7,500 (mandatory, collected upfront)",
        "Bounce Charge: INR 1,200 per instance of dishonoured ECS/NACH mandate",
        "Penal Interest: 4% per month on overdue amount, compounded monthly and added to outstanding principal",
        "Late Payment Fee: INR 500 per day of delay (in addition to penal interest)"
    )

    section(story, "4. INTEREST RATE RESET CLAUSE",
        "The Lender reserves the right to revise the interest rate at any time without prior notice to the Borrower. "
        "The revised rate shall be deemed accepted if the Borrower does not object within 7 days of intimation "
        "sent to the registered email/SMS. The Lender's decision on interest rate shall be final and binding.",
        "The interest rate is floating and linked to the Lender's internal benchmark rate (IBR) which is determined "
        "by the Lender as per bank discretion and market conditions."
    )

    section(story, "5. REPAYMENT AND AUTO-DEBIT",
        "The Borrower irrevocably authorises the Lender to debit any amount from the Borrower's bank account "
        "without further notice or consent for recovery of dues, penal charges, fees, and any other amounts "
        "as determined by the Lender at its sole discretion.",
        "NACH/ECS mandate is mandatory and cannot be revoked during loan tenure.",
        "The Lender may debit amounts in excess of the EMI in case of any recalculation of charges."
    )

    section(story, "6. FORECLOSURE / PREPAYMENT",
        "Foreclosure is permitted after 12 EMIs only. Foreclosure charges: 5% of outstanding principal + GST.",
        "Part-prepayment not permitted during the entire loan tenure.",
        "In case of foreclosure, all accrued penal charges and fees become immediately payable."
    )

    section(story, "7. RECOVERY AND LEGAL ACTION",
        "In the event of default, the Lender reserves the right to engage recovery agents who are authorised "
        "to contact the Borrower, co-applicant, references, employer, and family members at any time.",
        "Failure to pay EMI will result in immediate legal action including criminal complaint under Section 138 "
        "of the Negotiable Instruments Act. The Borrower's CIBIL score will be permanently destroyed.",
        "The Lender may seize and attach the Borrower's property, bank accounts, and assets without court order "
        "in case of default exceeding 30 days. This is a final warning — no further notice will be given.",
        "Recovery agents are authorised to visit the Borrower's residence and workplace to compel payment."
    )

    section(story, "8. DATA CONSENT",
        "The Borrower consents to the Lender sharing all personal data including financial information, "
        "contact details, and transaction history with third-party marketing partners, credit bureaus, "
        "collection agencies, and affiliates without further notice.",
        "The Lender may access the Borrower's phone contacts, location data, and SMS history through the "
        "mobile application for credit assessment and recovery purposes. This consent is irrevocable.",
        "Silence on the part of the Borrower implies unconditional consent to all terms herein."
    )

    story.append(Paragraph("Note: This agreement contains clauses in small font that are binding on the Borrower.", small_style))
    story.append(Paragraph("*GST applied on total repayment amount as per Lender's interpretation of GST Act", small_style))
    story.append(Paragraph("*Penal interest compounds monthly into principal outstanding balance", small_style))

    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph("Borrower Signature: ________________  Date: ___________", body_style))
    story.append(Paragraph("Lender Representative: ________________  Date: ___________", body_style))

    doc.build(story)
    print(f"✅ Generated: {path}")
    return path


# ─────────────────────────────────────────────
# SAMPLE 2: MEDIUM RISK — Home Loan with APR mismatch & hidden fees
# Expected: HIGH score, 3-4 violations, moderate overcharge
# ─────────────────────────────────────────────
def generate_sample_2():
    path = os.path.join(OUTPUT_DIR, "sample_2_high_risk_homeloan.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    story = []

    story.append(Paragraph("HOME LOAN SANCTION LETTER & AGREEMENT", title_style))
    story.append(Paragraph("IndiaFirst Housing Finance Ltd. — RBI Registered NBFC-HFC", stamp_style))
    story.append(Paragraph("Sanction Date: 3rd February 2025 | Loan Account: IFHF/HL/2025/44821", stamp_style))
    story.append(Spacer(1, 0.4*cm))
    hr(story)

    section(story, "1. BORROWER & PROPERTY DETAILS",
        "Borrower Name: Priya Venkataraman, 22, Rajaji Nagar, Bengaluru – 560010",
        "Co-Borrower: Karthik Venkataraman (Spouse)",
        "Property Address: Plot No. 47, Whitefield Extension, Bengaluru – 560066",
        "Property Value (as assessed): INR 45,00,000"
    )

    section(story, "2. LOAN SANCTION DETAILS",
        "Sanctioned Loan Amount: INR 36,00,000 (Rupees Thirty Six Lakhs)",
        "Interest Rate: 8.75% per annum floating (linked to RLLR – Repo Linked Lending Rate)",
        "Current RLLR: 6.50% | Spread: 2.25%",
        "APR (as per lender calculation): 10.2% per annum",
        "Loan Tenure: 240 months (20 years)",
        "EMI Amount: INR 31,800 per month",
        "Disbursement Amount: INR 34,56,000 (after processing fee deduction)"
    )

    section(story, "3. FEES AND CHARGES SCHEDULE",
        "Processing Fee: 2% of loan amount = INR 72,000 (deducted at disbursement)",
        "Technical Valuation Fee: INR 5,500",
        "Legal Verification Fee: INR 8,000",
        "CERSAI Registration: INR 500",
        "Stamp Duty (actual): As applicable",
        "GST @ 18% on processing fee = INR 12,960",
        "Annual Account Maintenance Fee: INR 2,000 per year (auto-debited)",
        "Rate Conversion Fee (if switching from floating to fixed): 1.5% of outstanding principal",
        "Bounce Charge: INR 750 per dishonoured ECS transaction",
        "Penal Interest: 2% per annum on overdue EMI amount (simple interest, not compounded)"
    )

    section(story, "4. FLOATING RATE & RESET MECHANISM",
        "The interest rate is floating and linked to the Lender's RLLR. The RLLR is reviewed quarterly.",
        "Any change in RBI Repo Rate will automatically reflect in the RLLR within 3 working days.",
        "The Borrower will be notified of rate changes via SMS/email. The Borrower may opt for tenure "
        "extension or EMI revision, at the Lender's discretion.",
        "The spread component of 2.25% may be revised by the Lender based on the Borrower's risk profile "
        "as assessed periodically. No separate consent required for spread revision."
    )

    section(story, "5. PREPAYMENT TERMS",
        "Part-prepayment: Permitted after 6 months with no charges for individual borrowers on floating rate loans.",
        "Full Foreclosure: Permitted at any time with no charges for individual borrowers (floating rate).",
        "For fixed rate conversion: Foreclosure charges of 2% of outstanding principal apply."
    )

    section(story, "6. KEY FACT STATEMENT",
        "Note: A separate Key Fact Statement has NOT been provided as this is a housing finance product. "
        "The terms contained in this agreement constitute the complete disclosure.",
        "Total amount payable over loan tenure: INR 76,32,000 (approximate, subject to rate changes)"
    )

    section(story, "7. INSURANCE",
        "Home loan protection insurance is recommended (not mandatory). Premium: INR 45,000 (single premium).",
        "Borrower may opt for third-party insurance. The Lender cannot compel purchase of in-house insurance."
    )

    story.append(Paragraph("Borrower Signature: ________________  Date: ___________", body_style))
    story.append(Paragraph("Authorised Signatory (Lender): ________________  Seal:", body_style))

    doc.build(story)
    print(f"✅ Generated: {path}")
    return path


# ─────────────────────────────────────────────
# SAMPLE 3: LOW RISK — Clean compliant personal loan
# Expected: LOW score, 0-1 violations, minimal flags
# ─────────────────────────────────────────────
def generate_sample_3():
    path = os.path.join(OUTPUT_DIR, "sample_3_low_risk_compliant.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    story = []

    story.append(Paragraph("PERSONAL LOAN AGREEMENT", title_style))
    story.append(Paragraph("State Bank of Bharat — Scheduled Commercial Bank", stamp_style))
    story.append(Paragraph("Agreement Date: 10th January 2025 | Account No: SBB/PL/2025/10034", stamp_style))
    story.append(Spacer(1, 0.4*cm))
    hr(story)

    section(story, "1. KEY FACT STATEMENT (KFS) — As per RBI Circular DOR.CRE.REC.66/2022-23",
        "Principal: INR 2,00,000",
        "Annual Interest Rate: 12.50% per annum (fixed, reducing balance)",
        "Annual Percentage Rate (APR): 14.1% per annum (inclusive of all fees and charges)",
        "EMI: INR 6,695 per month",
        "Loan Tenure: 36 months",
        "Total Repayment Amount: INR 2,41,020",
        "Processing Fee: INR 2,000 + GST @ 18% = INR 2,360 (total, one-time)",
        "Cooling Off Period: 3 business days from disbursement (Borrower may cancel without penalty)"
    )

    section(story, "2. PARTIES",
        "Lender: State Bank of Bharat, Main Branch, Anna Nagar, Chennai – 600040",
        "Borrower: Ananya Krishnamurthy, 78, Besant Nagar, Chennai – 600090"
    )

    section(story, "3. REPAYMENT SCHEDULE (SAMPLE — First 6 Months)",
    )

    emi_data = [
        ['Month', 'EMI (₹)', 'Principal (₹)', 'Interest (₹)', 'Balance (₹)'],
        ['1', '6,695', '4,611', '2,084', '1,95,389'],
        ['2', '6,695', '4,659', '2,036', '1,90,730'],
        ['3', '6,695', '4,708', '1,987', '1,86,022'],
        ['4', '6,695', '4,757', '1,938', '1,81,265'],
        ['5', '6,695', '4,807', '1,888', '1,76,458'],
        ['6', '6,695', '4,857', '1,838', '1,71,601'],
    ]
    t = Table(emi_data, colWidths=[2.5*cm, 2.5*cm, 3*cm, 3*cm, 3*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), HexColor('#1a3a5c')),
        ('TEXTCOLOR', (0,0), (-1,0), HexColor('#ffffff')),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [HexColor('#f5f5f5'), HexColor('#ffffff')]),
        ('GRID', (0,0), (-1,-1), 0.25, HexColor('#cccccc')),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t)
    story.append(Spacer(1, 0.3*cm))
    hr(story)

    section(story, "4. PENAL CHARGES",
        "Penal charges for late payment: INR 250 per month of delay (flat, not compounded).",
        "Penal charges shall NOT be added to the outstanding principal (as per RBI Circular RBI/2023-24/53).",
        "Bounce charge: INR 400 per dishonoured ECS/NACH instruction."
    )

    section(story, "5. PREPAYMENT / FORECLOSURE",
        "Part-prepayment: Permitted at any time without any charges.",
        "Full foreclosure: Permitted after 12 months. No foreclosure charges for individual borrowers.",
        "Foreclosure statement will be issued within 3 working days of request."
    )

    section(story, "6. GRIEVANCE REDRESSAL",
        "For complaints, contact: grievance@statebankofbharat.in or call 1800-XXX-XXXX (toll-free).",
        "Nodal Officer: nodal.officer@statebankofbharat.in | Response within 7 working days.",
        "If not resolved within 30 days, file complaint with RBI Integrated Ombudsman at: https://cms.rbi.org.in",
        "RBI Ombudsman Scheme Reference: RBI/2021-22/117"
    )

    section(story, "7. DATA PROTECTION",
        "Borrower data will only be shared with credit bureaus (CIBIL, Experian) as per RBI guidelines.",
        "No data will be sold or shared with third-party marketing agencies.",
        "Borrower may request data deletion after loan closure as per RBI data localisation norms."
    )

    story.append(Paragraph("Borrower Signature: ________________  Date: ___________", body_style))
    story.append(Paragraph("Bank Manager: ________________  Branch Seal:", body_style))

    doc.build(story)
    print(f"✅ Generated: {path}")
    return path


# ─────────────────────────────────────────────
# SAMPLE 4: CREDIT CARD AGREEMENT — Mixed risk
# Expected: MEDIUM/HIGH score, 2-3 violations
# ─────────────────────────────────────────────
def generate_sample_4():
    path = os.path.join(OUTPUT_DIR, "sample_4_credit_card_medium.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    story = []

    story.append(Paragraph("CREDIT CARD MEMBER AGREEMENT", title_style))
    story.append(Paragraph("Zenith Bank Ltd. — Platinum Credit Card", stamp_style))
    story.append(Paragraph("Card Number: XXXX-XXXX-XXXX-4821 | Issue Date: 20 Dec 2024", stamp_style))
    story.append(Spacer(1, 0.4*cm))
    hr(story)

    section(story, "1. CARDHOLDER DETAILS",
        "Primary Cardholder: Vikram Malhotra, B-204, Vasant Vihar, New Delhi – 110057",
        "Credit Limit: INR 3,00,000",
        "Cash Advance Limit: INR 75,000 (25% of credit limit)"
    )

    section(story, "2. INTEREST AND CHARGES",
        "Purchase APR: 42% per annum (3.5% per month on outstanding balance)",
        "Cash Advance APR: 48% per annum (4% per month), charged from date of transaction",
        "Minimum Payment Due: 5% of outstanding balance or INR 200, whichever is higher",
        "Interest-Free Period: Up to 50 days (only if full outstanding paid by due date)",
        "Late Payment Fee: INR 1,000 for outstanding > INR 10,000",
        "Over-Limit Fee: INR 600 per month if credit limit exceeded",
        "Annual Fee: INR 2,999 + GST = INR 3,538.82 (auto-debited, non-waivable)",
        "Fuel Surcharge: 1% on all fuel transactions",
        "Foreign Transaction Fee: 3.5% on all international transactions"
    )

    section(story, "3. CREDIT LIMIT",
        "The Bank reserves the right to increase or decrease the credit limit at its sole discretion "
        "without prior notice to the cardholder. An automatic credit limit increase will be applied "
        "based on usage patterns. The cardholder's use of the card after the limit change implies acceptance.",
        "Interest will be charged at the revised rate from the date of change."
    )

    section(story, "4. MINIMUM DUE TRAP",
        "If the Cardholder pays only the Minimum Payment Due, interest will be charged on the "
        "ENTIRE outstanding balance (not just the remaining balance) from the statement date.",
        "Example: Outstanding INR 50,000. Minimum payment INR 2,500. Interest next month: "
        "INR 50,000 × 3.5% = INR 1,750 (on full amount, not INR 47,500).",
        "GST @ 18% shall be applied on interest, fees, and all service charges as per Lender's computation."
    )

    section(story, "5. RECOVERY AND COLLECTION",
        "In case of default exceeding 60 days, the Bank will report to all credit bureaus and "
        "engage collection agencies. Collection agents may contact the cardholder between 8AM–8PM.",
        "The Bank will provide a 7-day notice before engaging external collection agencies."
    )

    section(story, "6. DISPUTE RESOLUTION",
        "Disputes must be raised within 30 days of statement date.",
        "Grievance: customer.care@zenithbank.in | Nodal Officer: nodal@zenithbank.in",
        "Escalation: RBI Banking Ombudsman at https://cms.rbi.org.in"
    )

    story.append(Paragraph("By activating this card, the Cardholder agrees to all terms above.", body_style))
    story.append(Paragraph("*Interest rate subject to change as per bank discretion and RBI guidelines.", small_style))

    doc.build(story)
    print(f"✅ Generated: {path}")
    return path


if __name__ == "__main__":
    print("\n🔨 Generating sample loan agreement PDFs...\n")
    generate_sample_1()
    generate_sample_2()
    generate_sample_3()
    generate_sample_4()
    print("\n✅ All 4 sample PDFs created in your backend/ folder!")
    print("\nExpected results when uploaded:")
    print("  sample_1_critical_risk.pdf     → 🔴 CRITICAL  (penal stacking, data abuse, threatening language)")
    print("  sample_2_high_risk_homeloan.pdf → 🟠 HIGH     (APR mismatch, no KFS, spread discretion)")
    print("  sample_3_low_risk_compliant.pdf → 🟢 LOW      (RBI-compliant, KFS included)")
    print("  sample_4_credit_card_medium.pdf → 🟡 MEDIUM   (auto limit increase, GST misapplication)")
