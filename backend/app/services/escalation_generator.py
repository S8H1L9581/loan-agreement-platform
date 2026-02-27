import json
import httpx
from io import BytesIO
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.colors import HexColor
from app.config import get_settings
from app.models.schemas import LoanExtraction, EMIAnalysis, Violation, EscalationLevel

settings = get_settings()

ESCALATION_PROMPT = """You are an expert Indian consumer rights lawyer. Generate formal escalation letters for loan agreement violations.

LOAN DETAILS:
{loan_data}

EMI VIOLATIONS:
{emi_data}

DETECTED VIOLATIONS:
{violations_data}

Generate exactly 3 escalation levels as JSON:
{{
  "escalations": [
    {{
      "level": 1,
      "title": "Bank/NBFC Complaint Email",
      "recipient": "<bank name> Grievance Redressal Officer",
      "subject": "<formal subject line>",
      "body": "<complete formal email body, 200-300 words, mentioning specific violations and refund demand>",
      "rbi_references": ["<list of RBI circular references cited>"]
    }},
    {{
      "level": 2,
      "title": "Nodal Officer Escalation",
      "recipient": "Nodal Officer, <bank name>",
      "subject": "<formal subject line>",
      "body": "<complete formal escalation letter, 250-350 words, referencing Level 1 non-response, legal consequences>",
      "rbi_references": ["<relevant RBI references>"]
    }},
    {{
      "level": 3,
      "title": "RBI Integrated Ombudsman Complaint",
      "recipient": "The Banking Ombudsman, Reserve Bank of India",
      "subject": "Complaint against <bank name> - Unfair Loan Practices",
      "body": "<complete ombudsman complaint, 300-400 words, all violations, compensation demand, CMS portal reference>",
      "rbi_references": ["RBI/2021-22/117", "<other relevant refs>"]
    }}
  ]
}}

RULES:
- Each letter must cite specific RBI circulars
- Include overcharge amount and refund demand
- Professional formal tone
- No hallucinated case numbers or dates
- Reference https://cms.rbi.org.in in Level 3"""


@retry(
    stop=stop_after_attempt(settings.groq_retries),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type((httpx.TimeoutException, httpx.ConnectError)),
)
async def call_groq_escalations(prompt: str) -> list:
    """Call Groq to generate escalation letters."""
    payload = {
        "model": settings.groq_model,
        "messages": [
            {
                "role": "system",
                "content": "You are an Indian consumer rights lawyer. Generate formal complaint letters. Return only valid JSON."
            },
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.15,
        "max_tokens": settings.groq_max_tokens,
        "response_format": {"type": "json_object"}
    }
    
    headers = {
        "Authorization": f"Bearer {settings.groq_api_key}",
        "Content-Type": "application/json"
    }
    
    async with httpx.AsyncClient(timeout=settings.groq_timeout) as client:
        response = await client.post(
            f"{settings.groq_base_url}/chat/completions",
            json=payload,
            headers=headers
        )
        response.raise_for_status()
        result = response.json()
        content = result["choices"][0]["message"]["content"]
        parsed = json.loads(content)
        return parsed.get("escalations", [])


async def generate_escalations(
    extraction: LoanExtraction,
    emi_analysis: EMIAnalysis,
    violations: list[Violation]
) -> list[EscalationLevel]:
    """Generate multi-level escalation letters."""
    
    loan_data = {
        "principal": extraction.principal,
        "interest_rate": extraction.interest_rate,
        "lender": extraction.lender_name,
        "borrower": extraction.borrower_name,
        "loan_type": extraction.loan_type,
        "tenure_months": extraction.tenure_months,
        "processing_fee": extraction.processing_fee
    }
    
    emi_data = {
        "expected_emi": emi_analysis.expected_emi,
        "stated_emi": emi_analysis.stated_emi,
        "emi_deviation": f"{emi_analysis.emi_deviation_percent}%",
        "overcharge_estimate": f"INR {emi_analysis.overcharge_estimate:,.0f}",
        "penal_impact": emi_analysis.penal_stacking_impact
    }
    
    violations_data = [
        {
            "issue": v.issue_type,
            "severity": v.severity,
            "rule": v.rule_triggered,
            "impact": v.financial_impact
        }
        for v in violations[:10]  # Top 10
    ]
    
    prompt = ESCALATION_PROMPT.format(
        loan_data=json.dumps(loan_data, indent=2),
        emi_data=json.dumps(emi_data, indent=2),
        violations_data=json.dumps(violations_data, indent=2)
    )
    
    try:
        raw_escalations = await call_groq_escalations(prompt)
        escalations = []
        for e in raw_escalations:
            try:
                escalations.append(EscalationLevel(
                    level=int(e.get("level", 1)),
                    title=e.get("title", ""),
                    recipient=e.get("recipient", ""),
                    subject=e.get("subject", ""),
                    body=e.get("body", ""),
                    rbi_references=e.get("rbi_references", [])
                ))
            except Exception as ee:
                logger.warning(f"Skipping malformed escalation: {ee}")
        
        logger.info(f"Generated {len(escalations)} escalation levels")
        return escalations
    except Exception as e:
        logger.error(f"Escalation generation failed: {e}")
        return []


def generate_escalation_pdf(escalations: list[EscalationLevel], extraction: LoanExtraction) -> bytes:
    """Generate a downloadable PDF of escalation letters."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=inch, leftMargin=inch,
                            topMargin=inch, bottomMargin=inch)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle', parent=styles['Title'],
        fontSize=16, textColor=HexColor('#1a1a2e'), spaceAfter=12
    )
    heading_style = ParagraphStyle(
        'CustomHeading', parent=styles['Heading2'],
        fontSize=12, textColor=HexColor('#16213e'), spaceAfter=6
    )
    body_style = ParagraphStyle(
        'CustomBody', parent=styles['Normal'],
        fontSize=10, leading=14, spaceAfter=6
    )
    
    story = []
    story.append(Paragraph("LOAN AGREEMENT ESCALATION PACKAGE", title_style))
    story.append(Paragraph(f"Borrower: {extraction.borrower_name or 'N/A'} | Lender: {extraction.lender_name or 'N/A'}", body_style))
    story.append(HRFlowable(width="100%", thickness=1, color=HexColor('#333366')))
    story.append(Spacer(1, 0.2 * inch))
    
    level_colors = {1: '#2d6a4f', 2: '#b5451b', 3: '#7b2d8b'}
    
    for esc in escalations:
        color = level_colors.get(esc.level, '#333366')
        story.append(Paragraph(
            f"LEVEL {esc.level}: {esc.title.upper()}",
            ParagraphStyle('LevelTitle', parent=heading_style, textColor=HexColor(color))
        ))
        story.append(Paragraph(f"<b>To:</b> {esc.recipient}", body_style))
        story.append(Paragraph(f"<b>Subject:</b> {esc.subject}", body_style))
        story.append(Spacer(1, 0.1 * inch))
        story.append(Paragraph(esc.body.replace('\n', '<br/>'), body_style))
        
        if esc.rbi_references:
            story.append(Spacer(1, 0.1 * inch))
            story.append(Paragraph(f"<b>RBI References:</b> {', '.join(esc.rbi_references)}", body_style))
        
        story.append(HRFlowable(width="100%", thickness=0.5, color=HexColor('#cccccc')))
        story.append(Spacer(1, 0.3 * inch))
    
    doc.build(story)
    return buffer.getvalue()
