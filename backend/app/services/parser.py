import pdfplumber
import fitz  # PyMuPDF
import re
import json
import httpx
from typing import Optional
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from app.config import get_settings
from app.models.schemas import LoanExtraction


settings = get_settings()


def extract_text_pdfplumber(file_bytes: bytes) -> str:
    """Primary PDF text extraction using pdfplumber."""
    try:
        import io
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            pages = []
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    pages.append(text)
            return "\n".join(pages)
    except Exception as e:
        logger.warning(f"pdfplumber failed: {e}, trying PyMuPDF fallback")
        return ""


def extract_text_pymupdf(file_bytes: bytes) -> str:
    """Fallback PDF text extraction using PyMuPDF."""
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        pages = []
        for page in doc:
            pages.append(page.get_text())
        doc.close()
        return "\n".join(pages)
    except Exception as e:
        logger.error(f"PyMuPDF also failed: {e}")
        return ""


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Try pdfplumber first, fallback to PyMuPDF."""
    text = extract_text_pdfplumber(file_bytes)
    if len(text.strip()) < 100:
        logger.info("Switching to PyMuPDF fallback for better extraction")
        text = extract_text_pymupdf(file_bytes)
    return text


def preprocess_text(raw_text: str) -> str:
    """Clean and normalize extracted text."""
    text = re.sub(r'\n{3,}', '\n\n', raw_text)
    text = re.sub(r'[ \t]{2,}', ' ', text)
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)
    return text.strip()


EXTRACTION_PROMPT = """You are an expert Indian financial document analyst. Extract ALL financial terms from this loan/credit card/NBFC agreement.

Return ONLY valid JSON with this exact schema:
{
  "principal": <float, loan amount in INR>,
  "interest_rate": <float, annual interest % per year>,
  "apr": <float, annual percentage rate if mentioned, else 0>,
  "emi_stated": <float, EMI amount in INR if stated, else 0>,
  "tenure_months": <int, loan tenure in months>,
  "processing_fee": <float, absolute amount in INR>,
  "processing_fee_percent": <float, processing fee as % of principal>,
  "penal_interest_rate": <float, penal/late payment interest rate per annum>,
  "gst_percent": <float, GST rate applied, default 18>,
  "bounce_charge": <float, bounce/dishonour charge in INR>,
  "foreclosure_clause": <string, foreclosure/prepayment clause text, max 200 chars>,
  "auto_debit_consent": <bool, true if NACH/auto-debit mandate mentioned>,
  "recovery_agent_clause": <bool, true if recovery agent authorization mentioned>,
  "floating_rate": <bool, true if floating/variable rate>,
  "rate_reset_clause": <string, rate reset frequency clause, max 200 chars>,
  "bank_discretion_clause": <bool, true if "as per bank discretion" or similar vague clause>,
  "loan_type": <string, one of: personal, home, auto, credit_card, business, gold, nbfc>,
  "lender_name": <string, name of bank/NBFC>,
  "borrower_name": <string, borrower name>,
  "agreement_date": <string, date of agreement>,
  "raw_text_excerpt": <string, first 300 chars of document>
}

RULES:
- Return ONLY JSON, no explanation
- Use 0 for missing numeric values
- Use empty string "" for missing text values
- Do NOT hallucinate values not present in the document
- If interest rate is monthly, convert to annual (multiply by 12)

DOCUMENT TEXT:
"""


@retry(
    stop=stop_after_attempt(settings.groq_retries),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type((httpx.TimeoutException, httpx.ConnectError)),
)
async def call_groq_extraction(text: str) -> dict:
    """Call Groq API for structured loan data extraction."""
    truncated_text = text[:6000]  # Stay within token limits
    
    payload = {
        "model": settings.groq_model,
        "messages": [
            {
                "role": "system",
                "content": "You are a precise financial document parser. Always return valid JSON only."
            },
            {
                "role": "user",
                "content": EXTRACTION_PROMPT + truncated_text
            }
        ],
        "temperature": settings.groq_temperature,
        "max_tokens": 1024,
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
        return json.loads(content)


async def parse_document(file_bytes: Optional[bytes] = None, raw_text: Optional[str] = None) -> LoanExtraction:
    """Main entry point: extract loan data from PDF or raw text."""
    if file_bytes:
        raw = extract_text_from_pdf(file_bytes)
        text = preprocess_text(raw)
    elif raw_text:
        text = preprocess_text(raw_text)
    else:
        raise ValueError("Either file_bytes or raw_text must be provided")
    
    if len(text) < 50:
        logger.warning("Very short document text extracted, may be scanned/image PDF")
    
    logger.info(f"Extracted {len(text)} characters from document")
    
    try:
        extracted = await call_groq_extraction(text)
        extraction = LoanExtraction(**extracted)
        extraction.raw_text_excerpt = text[:300]
        logger.info(f"Successfully extracted loan data: principal={extraction.principal}, rate={extraction.interest_rate}%")
        return extraction
    except Exception as e:
        logger.error(f"Groq extraction failed: {e}")
        # Return safe defaults on failure
        return LoanExtraction(raw_text_excerpt=text[:300])
