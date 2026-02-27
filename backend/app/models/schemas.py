from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class LoanExtraction(BaseModel):
    principal: float = 0.0
    interest_rate: float = 0.0
    apr: float = 0.0
    emi_stated: float = 0.0
    tenure_months: int = 0
    processing_fee: float = 0.0
    processing_fee_percent: float = 0.0
    penal_interest_rate: float = 0.0
    gst_percent: float = 18.0
    bounce_charge: float = 0.0
    foreclosure_clause: str = ""
    auto_debit_consent: bool = False
    recovery_agent_clause: bool = False
    floating_rate: bool = False
    rate_reset_clause: str = ""
    bank_discretion_clause: bool = False
    loan_type: str = "personal"
    lender_name: str = ""
    borrower_name: str = ""
    agreement_date: str = ""
    raw_text_excerpt: str = ""


class EMIAnalysis(BaseModel):
    expected_emi: float
    stated_emi: float
    emi_deviation_percent: float
    total_expected_repayment: float
    total_stated_repayment: float
    effective_interest_rate: float
    penal_stacking_impact: float
    hidden_fee_impact: float
    overcharge_estimate: float
    emi_flag: bool
    apr_mismatch: bool
    repayment_mismatch: bool


class Violation(BaseModel):
    issue_type: str
    severity: str  # LOW | MEDIUM | HIGH | CRITICAL
    rule_triggered: str
    clause_reference: str
    financial_impact: float
    confidence_score: float


class EscalationLevel(BaseModel):
    level: int
    title: str
    recipient: str
    subject: str
    body: str
    rbi_references: List[str]


class RiskScore(BaseModel):
    total_score: float
    emi_deviation_score: float
    hidden_fee_score: float
    rbi_violation_score: float
    penal_stacking_score: float
    transparency_score: float
    ambiguity_score: float
    risk_category: str  # LOW | MEDIUM | HIGH | CRITICAL
    appeal_success_probability: float


class BehavioralAlert(BaseModel):
    threat_language_detected: bool
    aggressive_tone_detected: bool
    consent_misuse_detected: bool
    data_abuse_clause_detected: bool
    consumer_risk_alert: str


class AuditResponse(BaseModel):
    extraction: LoanExtraction
    emi_analysis: EMIAnalysis
    violations: List[Violation]
    escalations: List[EscalationLevel]
    risk_score: RiskScore
    behavioral_alert: BehavioralAlert
    compliance_summary: str
    confidence_overall: float
    processing_time_ms: float


class AuditRequest(BaseModel):
    file_base64: Optional[str] = None
    raw_text: Optional[str] = None
