from loguru import logger
from app.models.schemas import LoanExtraction, EMIAnalysis, Violation, RiskScore


def compute_risk_score(
    extraction: LoanExtraction,
    emi_analysis: EMIAnalysis,
    violations: list[Violation]
) -> RiskScore:
    """Compute weighted risk intelligence score (0–100)."""
    
    # 1. EMI Deviation Score (0–25 points)
    emi_score = 0.0
    if emi_analysis.emi_deviation_percent > 0:
        emi_score = min(25.0, emi_analysis.emi_deviation_percent * 5)
    
    # 2. Hidden Fee Score (0–20 points)
    hidden_fee_score = 0.0
    if extraction.principal > 0 and emi_analysis.hidden_fee_impact > 0:
        fee_ratio = emi_analysis.hidden_fee_impact / extraction.principal * 100
        hidden_fee_score = min(20.0, fee_ratio * 4)
    
    # 3. RBI Violation Score (0–25 points)
    severity_weights = {"LOW": 2, "MEDIUM": 5, "HIGH": 10, "CRITICAL": 15}
    rbi_score = 0.0
    for v in violations:
        rbi_score += severity_weights.get(v.severity, 3) * v.confidence_score
    rbi_score = min(25.0, rbi_score)
    
    # 4. Penal Stacking Score (0–10 points)
    penal_score = 0.0
    if extraction.principal > 0 and emi_analysis.penal_stacking_impact > 0:
        penal_ratio = emi_analysis.penal_stacking_impact / extraction.principal * 100
        penal_score = min(10.0, penal_ratio * 10)
    
    # 5. Transparency Score (0–10 points, higher = worse)
    transparency_score = 0.0
    if extraction.apr == 0:
        transparency_score += 3
    if not extraction.foreclosure_clause:
        transparency_score += 2
    if extraction.bank_discretion_clause:
        transparency_score += 3
    if extraction.floating_rate and not extraction.rate_reset_clause:
        transparency_score += 2
    transparency_score = min(10.0, transparency_score)
    
    # 6. Ambiguity Score (0–10 points)
    ambiguity_score = 0.0
    if extraction.bank_discretion_clause:
        ambiguity_score += 4
    if extraction.floating_rate and not extraction.rate_reset_clause:
        ambiguity_score += 3
    if extraction.recovery_agent_clause and not extraction.auto_debit_consent:
        ambiguity_score += 3
    ambiguity_score = min(10.0, ambiguity_score)
    
    total_score = round(
        emi_score + hidden_fee_score + rbi_score +
        penal_score + transparency_score + ambiguity_score,
        2
    )
    total_score = min(100.0, total_score)
    
    # Risk Category
    if total_score < 20:
        risk_category = "LOW"
    elif total_score < 40:
        risk_category = "MEDIUM"
    elif total_score < 65:
        risk_category = "HIGH"
    else:
        risk_category = "CRITICAL"
    
    # Appeal Success Probability
    # Higher score = more violations = better appeal chances
    appeal_probability = round(min(0.95, total_score / 100 * 1.3 + 0.2), 2)
    if total_score < 10:
        appeal_probability = 0.15
    
    logger.info(
        f"Risk Score: {total_score} | Category: {risk_category} | "
        f"Appeal Probability: {appeal_probability}"
    )
    
    return RiskScore(
        total_score=total_score,
        emi_deviation_score=round(emi_score, 2),
        hidden_fee_score=round(hidden_fee_score, 2),
        rbi_violation_score=round(rbi_score, 2),
        penal_stacking_score=round(penal_score, 2),
        transparency_score=round(transparency_score, 2),
        ambiguity_score=round(ambiguity_score, 2),
        risk_category=risk_category,
        appeal_success_probability=appeal_probability
    )
