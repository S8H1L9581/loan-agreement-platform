import numpy as np
from loguru import logger
from app.models.schemas import LoanExtraction, EMIAnalysis


def compute_emi(principal: float, annual_rate: float, tenure_months: int) -> float:
    """
    Deterministic EMI calculation.
    EMI = P × r × (1+r)^n / ((1+r)^n − 1)
    """
    if principal <= 0 or tenure_months <= 0:
        return 0.0
    
    if annual_rate <= 0:
        # Zero interest: simple division
        return round(principal / tenure_months, 2)
    
    r = annual_rate / (12 * 100)  # Monthly rate
    n = tenure_months
    
    numerator = principal * r * ((1 + r) ** n)
    denominator = ((1 + r) ** n) - 1
    
    if denominator == 0:
        return 0.0
    
    return round(numerator / denominator, 2)


def compute_effective_rate(principal: float, emi: float, tenure_months: int) -> float:
    """Compute effective annual interest rate from EMI using Newton-Raphson."""
    if principal <= 0 or emi <= 0 or tenure_months <= 0:
        return 0.0
    
    # If total payment < principal, no interest
    if emi * tenure_months <= principal:
        return 0.0
    
    # Newton-Raphson iteration
    r = 0.01  # Initial guess: 1% monthly
    for _ in range(1000):
        f = principal * r * ((1 + r) ** tenure_months) / (((1 + r) ** tenure_months) - 1) - emi
        df = (principal * (((1 + r) ** tenure_months) * (1 + tenure_months * r) - (1 + r))) / (
            ((1 + r) * (((1 + r) ** tenure_months) - 1) ** 2)
        )
        if df == 0:
            break
        r_new = r - f / df
        if abs(r_new - r) < 1e-10:
            r = r_new
            break
        r = r_new
    
    if r < 0:
        return 0.0
    
    return round(r * 12 * 100, 4)  # Annualized


def analyze_emi(extraction: LoanExtraction) -> EMIAnalysis:
    """Run complete EMI analysis against stated loan terms."""
    principal = extraction.principal
    annual_rate = extraction.interest_rate
    tenure = extraction.tenure_months
    stated_emi = extraction.emi_stated
    processing_fee = extraction.processing_fee
    processing_fee_pct = extraction.processing_fee_percent
    gst_pct = extraction.gst_percent
    bounce_charge = extraction.bounce_charge
    penal_rate = extraction.penal_interest_rate

    # Resolve processing fee
    if processing_fee == 0 and processing_fee_pct > 0 and principal > 0:
        processing_fee = round((processing_fee_pct / 100) * principal, 2)
    
    # GST on processing fee
    gst_on_fee = round(processing_fee * (gst_pct / 100), 2)
    total_processing = processing_fee + gst_on_fee

    # Expected EMI
    expected_emi = compute_emi(principal, annual_rate, tenure)

    # Total repayment
    total_expected = round(expected_emi * tenure, 2) if expected_emi > 0 else 0.0
    total_stated = round(stated_emi * tenure, 2) if stated_emi > 0 else 0.0

    # Effective rate from stated EMI
    effective_rate = 0.0
    if stated_emi > 0 and principal > 0 and tenure > 0:
        effective_rate = compute_effective_rate(principal, stated_emi, tenure)
    elif expected_emi > 0 and principal > 0 and tenure > 0:
        effective_rate = compute_effective_rate(principal, expected_emi, tenure)

    # EMI deviation
    emi_deviation = 0.0
    if expected_emi > 0 and stated_emi > 0:
        emi_deviation = round(abs(stated_emi - expected_emi) / expected_emi * 100, 4)

    # Penal stacking: if penal interest applies for 3 months on 1 EMI default
    penal_stacking_impact = 0.0
    if penal_rate > 0 and principal > 0:
        monthly_penal = (penal_rate / 12 / 100) * principal
        penal_stacking_impact = round(monthly_penal * 3, 2)  # 3 months stacking

    # Hidden fee impact
    hidden_fee_impact = round(total_processing, 2)

    # Overcharge estimate
    overcharge = 0.0
    if total_stated > total_expected and total_expected > 0:
        overcharge = round(total_stated - total_expected, 2)
    overcharge += hidden_fee_impact  # Add undisclosed fees

    # Flags
    emi_flag = emi_deviation > 1.5
    apr_mismatch = (extraction.apr > 0) and (abs(extraction.apr - effective_rate) > 2.0)
    repayment_mismatch = (total_stated > 0) and (abs(total_stated - total_expected) / max(total_expected, 1) > 0.02)

    logger.info(
        f"EMI Analysis: expected={expected_emi}, stated={stated_emi}, "
        f"deviation={emi_deviation}%, overcharge={overcharge}"
    )

    return EMIAnalysis(
        expected_emi=expected_emi,
        stated_emi=stated_emi if stated_emi > 0 else expected_emi,
        emi_deviation_percent=emi_deviation,
        total_expected_repayment=total_expected,
        total_stated_repayment=total_stated if total_stated > 0 else total_expected,
        effective_interest_rate=effective_rate,
        penal_stacking_impact=penal_stacking_impact,
        hidden_fee_impact=hidden_fee_impact,
        overcharge_estimate=overcharge,
        emi_flag=emi_flag,
        apr_mismatch=apr_mismatch,
        repayment_mismatch=repayment_mismatch
    )
