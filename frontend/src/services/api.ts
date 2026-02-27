import axios, { AxiosProgressEvent } from 'axios';

const API_BASE = '/api';

export interface LoanExtraction {
  principal: number;
  interest_rate: number;
  apr: number;
  emi_stated: number;
  tenure_months: number;
  processing_fee: number;
  processing_fee_percent: number;
  penal_interest_rate: number;
  gst_percent: number;
  bounce_charge: number;
  foreclosure_clause: string;
  auto_debit_consent: boolean;
  recovery_agent_clause: boolean;
  floating_rate: boolean;
  rate_reset_clause: string;
  bank_discretion_clause: boolean;
  loan_type: string;
  lender_name: string;
  borrower_name: string;
  agreement_date: string;
  raw_text_excerpt: string;
}

export interface EMIAnalysis {
  expected_emi: number;
  stated_emi: number;
  emi_deviation_percent: number;
  total_expected_repayment: number;
  total_stated_repayment: number;
  effective_interest_rate: number;
  penal_stacking_impact: number;
  hidden_fee_impact: number;
  overcharge_estimate: number;
  emi_flag: boolean;
  apr_mismatch: boolean;
  repayment_mismatch: boolean;
}

export interface Violation {
  issue_type: string;
  severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  rule_triggered: string;
  clause_reference: string;
  financial_impact: number;
  confidence_score: number;
}

export interface EscalationLevel {
  level: number;
  title: string;
  recipient: string;
  subject: string;
  body: string;
  rbi_references: string[];
}

export interface RiskScore {
  total_score: number;
  emi_deviation_score: number;
  hidden_fee_score: number;
  rbi_violation_score: number;
  penal_stacking_score: number;
  transparency_score: number;
  ambiguity_score: number;
  risk_category: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  appeal_success_probability: number;
}

export interface BehavioralAlert {
  threat_language_detected: boolean;
  aggressive_tone_detected: boolean;
  consent_misuse_detected: boolean;
  data_abuse_clause_detected: boolean;
  consumer_risk_alert: string;
}

export interface AuditResponse {
  extraction: LoanExtraction;
  emi_analysis: EMIAnalysis;
  violations: Violation[];
  escalations: EscalationLevel[];
  risk_score: RiskScore;
  behavioral_alert: BehavioralAlert;
  compliance_summary: string;
  confidence_overall: number;
  processing_time_ms: number;
}

export const auditAPI = {
  uploadPDF: async (
    file: File,
    onProgress?: (p: number) => void
  ): Promise<AuditResponse> => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await axios.post(`${API_BASE}/audit/upload`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: (e: AxiosProgressEvent) => {
        if (onProgress && e.total) {
          onProgress(Math.round((e.loaded / e.total) * 100));
        }
      },
    });
    return response.data;
  },

  auditText: async (text: string): Promise<AuditResponse> => {
    const formData = new FormData();
    formData.append('raw_text', text);
    const response = await axios.post(`${API_BASE}/audit/text`, formData);
    return response.data;
  },

  downloadPDF: async (
    escalations: EscalationLevel[],
    extraction: LoanExtraction
  ): Promise<Blob> => {
    const response = await axios.post(
      `${API_BASE}/audit/download-pdf`,
      { escalations, extraction },
      { responseType: 'blob' }
    );
    return response.data;
  },
};
