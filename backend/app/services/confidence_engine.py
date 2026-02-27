from app.models.schemas import LoanExtraction, EMIAnalysis, Violation


def compute_overall_confidence(
    extraction: LoanExtraction,
    emi_analysis: EMIAnalysis,
    violations: list[Violation]
) -> float:
    """
    Compute overall system confidence (0.0 – 1.0).
    Based on data completeness and violation confidence scores.
    """
    scores = []
    
    # Extraction completeness
    extraction_score = 0.0
    if extraction.principal > 0:
        extraction_score += 0.25
    if extraction.interest_rate > 0:
        extraction_score += 0.2
    if extraction.tenure_months > 0:
        extraction_score += 0.15
    if extraction.lender_name:
        extraction_score += 0.1
    if extraction.emi_stated > 0:
        extraction_score += 0.15
    if extraction.processing_fee > 0 or extraction.processing_fee_percent > 0:
        extraction_score += 0.15
    scores.append(extraction_score)
    
    # EMI analysis confidence
    emi_score = 0.0
    if emi_analysis.expected_emi > 0:
        emi_score = 0.9
    elif emi_analysis.stated_emi > 0:
        emi_score = 0.5
    scores.append(emi_score)
    
    # Violation detection confidence
    if violations:
        avg_violation_conf = sum(v.confidence_score for v in violations) / len(violations)
        scores.append(avg_violation_conf)
    else:
        scores.append(0.5)  # Neutral when no violations
    
    overall = round(sum(scores) / len(scores), 4)
    return min(1.0, overall)
