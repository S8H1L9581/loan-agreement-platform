import json
import httpx
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from app.config import get_settings
from app.models.schemas import LoanExtraction, EMIAnalysis, Violation
from app.services.compliance_rag import build_compliance_context
from app.models.schemas import BehavioralAlert

settings = get_settings()

VIOLATION_PROMPT = """You are an expert Indian banking law compliance officer. Analyze the loan agreement data and detect violations.

RBI COMPLIANCE CONTEXT:
{compliance_context}

LOAN AGREEMENT DATA:
{loan_data}

EMI ANALYSIS:
{emi_analysis}

Detect ALL violations and return a JSON array. Each violation MUST follow this exact schema:
{{
  "issue_type": "<string: type of violation>",
  "severity": "<string: LOW|MEDIUM|HIGH|CRITICAL>",
  "rule_triggered": "<string: exact RBI circular/rule violated>",
  "clause_reference": "<string: specific clause in the agreement>",
  "financial_impact": <float: estimated financial impact in INR>,
  "confidence_score": <float: 0.0 to 1.0>
}}

Return JSON: {{"violations": [...]}}

DETECTION RULES:
1. GST misapplication on interest (should be on fees only) → HIGH
2. Penal interest compounded into principal → CRITICAL
3. Processing fee > 3% of principal → HIGH
4. No KFS mentioned → HIGH (DLG 2022)
5. "Bank discretion" rate change clause → HIGH
6. Floating rate without reset frequency → MEDIUM
7. Recovery agent clause without consent → HIGH
8. EMI deviation > 1.5% → CRITICAL
9. APR not disclosed → HIGH
10. Auto-debit mandate without opt-out → MEDIUM
11. Bounce charge > Rs 500 per instance → MEDIUM
12. No grievance redressal mechanism → MEDIUM
13. Penal interest > 3% per month → HIGH
14. Multiple penalty stacking on same default → CRITICAL

Only include violations you are confident exist based on the data. Do NOT hallucinate violations."""


@retry(
    stop=stop_after_attempt(settings.groq_retries),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type((httpx.TimeoutException, httpx.ConnectError)),
)
async def call_groq_violations(prompt: str) -> list:
    """Call Groq for violation detection."""
    payload = {
        "model": settings.groq_model,
        "messages": [
            {
                "role": "system",
                "content": "You are a precise Indian banking compliance analyzer. Return only valid JSON."
            },
            {"role": "user", "content": prompt}
        ],
        "temperature": settings.groq_temperature,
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
        return parsed.get("violations", [])


async def detect_violations(extraction: LoanExtraction, emi_analysis: EMIAnalysis) -> list[Violation]:
    """Detect all RBI compliance violations in the loan agreement."""
    
    # Build RAG context
    query = f"{extraction.loan_type} loan {extraction.lender_name} {extraction.interest_rate}% interest processing fee {extraction.processing_fee}"
    compliance_context = build_compliance_context(query)
    
    loan_data = {
        "principal": extraction.principal,
        "interest_rate": extraction.interest_rate,
        "apr": extraction.apr,
        "emi_stated": extraction.emi_stated,
        "tenure_months": extraction.tenure_months,
        "processing_fee": extraction.processing_fee,
        "processing_fee_percent": extraction.processing_fee_percent,
        "penal_interest_rate": extraction.penal_interest_rate,
        "gst_percent": extraction.gst_percent,
        "bounce_charge": extraction.bounce_charge,
        "foreclosure_clause": extraction.foreclosure_clause,
        "auto_debit_consent": extraction.auto_debit_consent,
        "recovery_agent_clause": extraction.recovery_agent_clause,
        "floating_rate": extraction.floating_rate,
        "bank_discretion_clause": extraction.bank_discretion_clause,
        "loan_type": extraction.loan_type,
        "lender_name": extraction.lender_name
    }
    
    emi_data = {
        "expected_emi": emi_analysis.expected_emi,
        "stated_emi": emi_analysis.stated_emi,
        "emi_deviation_percent": emi_analysis.emi_deviation_percent,
        "overcharge_estimate": emi_analysis.overcharge_estimate,
        "emi_flag": emi_analysis.emi_flag,
        "apr_mismatch": emi_analysis.apr_mismatch,
        "penal_stacking_impact": emi_analysis.penal_stacking_impact
    }
    
    prompt = VIOLATION_PROMPT.format(
        compliance_context=compliance_context[:3000],
        loan_data=json.dumps(loan_data, indent=2),
        emi_analysis=json.dumps(emi_data, indent=2)
    )
    
    try:
        raw_violations = await call_groq_violations(prompt)
        violations = []
        for v in raw_violations:
            try:
                violations.append(Violation(
                    issue_type=v.get("issue_type", "Unknown"),
                    severity=v.get("severity", "MEDIUM"),
                    rule_triggered=v.get("rule_triggered", ""),
                    clause_reference=v.get("clause_reference", ""),
                    financial_impact=float(v.get("financial_impact", 0)),
                    confidence_score=float(v.get("confidence_score", 0.5))
                ))
            except Exception as ve:
                logger.warning(f"Skipping malformed violation: {ve}")
        
        logger.info(f"Detected {len(violations)} violations")
        return violations
    except Exception as e:
        logger.error(f"Violation detection failed: {e}")
        return []

BEHAVIORAL_KEYWORDS = {
    "threat_language": [
        "legal action", "criminal complaint", "arrest", "police", "FIR",
        "court proceedings", "seize", "attachment", "property seizure",
        "CIBIL destroy", "credit score destroy"
    ],
    "aggressive_tone": [
        "immediate payment", "failure to pay will result", "dire consequences",
        "last notice", "final warning", "no further notice", "compel you"
    ],
    "consent_misuse": [
        "deemed consent", "implied consent", "silence implies", "unconditional authority",
        "irrevocable mandate", "without further notice", "automatic renewal"
    ],
    "data_abuse": [
        "share with third parties", "sell data", "marketing purposes",
        "contact references without notice", "access contacts", "access location"
    ]
}


def detect_behavioral_issues(raw_text: str) -> BehavioralAlert:
    """Detect threatening language, consent misuse, and data abuse in document text."""
    text_lower = raw_text.lower()
    
    threat_found = any(kw in text_lower for kw in BEHAVIORAL_KEYWORDS["threat_language"])
    aggressive_found = any(kw in text_lower for kw in BEHAVIORAL_KEYWORDS["aggressive_tone"])
    consent_found = any(kw in text_lower for kw in BEHAVIORAL_KEYWORDS["consent_misuse"])
    data_found = any(kw in text_lower for kw in BEHAVIORAL_KEYWORDS["data_abuse"])
    
    alert_parts = []
    if threat_found:
        alert_parts.append("threatening recovery language")
    if aggressive_found:
        alert_parts.append("aggressive collection tone")
    if consent_found:
        alert_parts.append("implied/irrevocable consent clauses")
    if data_found:
        alert_parts.append("potential data misuse clauses")
    
    consumer_alert = (
        "⚠️ CONSUMER RISK ALERT: " + ", ".join(alert_parts)
        if alert_parts
        else "No significant behavioral risks detected"
    )
    
    return BehavioralAlert(
        threat_language_detected=threat_found,
        aggressive_tone_detected=aggressive_found,
        consent_misuse_detected=consent_found,
        data_abuse_clause_detected=data_found,
        consumer_risk_alert=consumer_alert
    )