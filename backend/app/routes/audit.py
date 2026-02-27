import time
import base64
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import Response
from loguru import logger

from app.models.schemas import AuditResponse
from app.services.parser import parse_document
from app.services.emi_engine import analyze_emi
from app.services.violation_detector import detect_violations, detect_behavioral_issues
from app.services.escalation_generator import generate_escalations, generate_escalation_pdf
from app.services.risk_engine import compute_risk_score
from app.services.confidence_engine import compute_overall_confidence

router = APIRouter(prefix="/api/audit", tags=["audit"])


@router.post("/upload", response_model=AuditResponse)
async def audit_document(file: UploadFile = File(...)):
    """Upload a PDF loan agreement and run full AI audit."""
    start_time = time.time()
    
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    file_bytes = await file.read()
    if len(file_bytes) > 10 * 1024 * 1024:  # 10MB limit
        raise HTTPException(status_code=400, detail="File size exceeds 10MB limit")
    
    logger.info(f"Processing document: {file.filename} ({len(file_bytes)} bytes)")
    
    return await _run_full_audit(file_bytes=file_bytes, raw_text=None, start_time=start_time)


@router.post("/text", response_model=AuditResponse)
async def audit_text(raw_text: str = Form(...)):
    """Paste raw loan agreement text for audit."""
    start_time = time.time()
    
    if len(raw_text.strip()) < 50:
        raise HTTPException(status_code=400, detail="Text too short for analysis")
    
    logger.info(f"Processing raw text ({len(raw_text)} chars)")
    
    return await _run_full_audit(file_bytes=None, raw_text=raw_text, start_time=start_time)


async def _run_full_audit(file_bytes, raw_text, start_time):
    """Orchestrate the complete 8-stage audit pipeline."""
    
    # Stage 1: Parse & Extract
    logger.info("Stage 1: Extracting loan data...")
    extraction = await parse_document(file_bytes=file_bytes, raw_text=raw_text)
    
    # Stage 2: EMI Analysis (deterministic, no AI)
    logger.info("Stage 2: Running EMI engine...")
    emi_analysis = analyze_emi(extraction)
    
    # Stage 3: Violation Detection (RAG + Groq)
    logger.info("Stage 3: Detecting RBI violations...")
    violations = await detect_violations(extraction, emi_analysis)
    
    # Stage 4: Behavioral Analysis (deterministic)
    logger.info("Stage 4: Behavioral analysis...")
    raw_text_for_behavior = extraction.raw_text_excerpt or (raw_text or "")
    behavioral_alert = detect_behavioral_issues(raw_text_for_behavior)
    
    # Stage 5: Escalation Generation
    logger.info("Stage 5: Generating escalation letters...")
    escalations = await generate_escalations(extraction, emi_analysis, violations)
    
    # Stage 6: Risk Scoring
    logger.info("Stage 6: Computing risk score...")
    risk_score = compute_risk_score(extraction, emi_analysis, violations)
    
    # Stage 7: Confidence Scoring
    logger.info("Stage 7: Computing confidence...")
    confidence = compute_overall_confidence(extraction, emi_analysis, violations)
    
    processing_ms = round((time.time() - start_time) * 1000, 2)
    logger.info(f"Audit complete in {processing_ms}ms | Risk: {risk_score.risk_category} | Confidence: {confidence}")
    
    # Compliance summary
    critical_count = sum(1 for v in violations if v.severity == "CRITICAL")
    high_count = sum(1 for v in violations if v.severity == "HIGH")
    compliance_summary = (
        f"Found {len(violations)} violation(s): {critical_count} CRITICAL, {high_count} HIGH. "
        f"Estimated overcharge: ₹{emi_analysis.overcharge_estimate:,.0f}. "
        f"Risk Category: {risk_score.risk_category}. "
        f"Appeal Success: {risk_score.appeal_success_probability * 100:.0f}%."
    )
    
    return AuditResponse(
        extraction=extraction,
        emi_analysis=emi_analysis,
        violations=violations,
        escalations=escalations,
        risk_score=risk_score,
        behavioral_alert=behavioral_alert,
        compliance_summary=compliance_summary,
        confidence_overall=confidence,
        processing_time_ms=processing_ms
    )


@router.post("/download-pdf")
async def download_escalation_pdf(body: dict):
    """Generate and return escalation PDF as download."""
    from app.models.schemas import EscalationLevel, LoanExtraction
    
    try:
        escalations_raw = body.get("escalations", [])
        extraction_raw = body.get("extraction", {})
        
        escalations = [EscalationLevel(**e) for e in escalations_raw]
        extraction = LoanExtraction(**extraction_raw)
        
        pdf_bytes = generate_escalation_pdf(escalations, extraction)
        
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": "attachment; filename=escalation_letters.pdf"
            }
        )
    except Exception as e:
        logger.error(f"PDF generation failed: {e}")
        raise HTTPException(status_code=500, detail="PDF generation failed")
