"""
FastAPI Backend for PII Shield - Adaptive Intelligent Redaction System

This module implements the FastAPI application that provides endpoints for:
1. Health check
2. PII Analysis
3. PII Anonymization

Security Features:
- Input validation with Pydantic
- Rate limiting considerations
- CORS enabled for extension communication
- Error handling with appropriate HTTP status codes
- Request/response logging
"""

import logging
from contextlib import asynccontextmanager
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi import UploadFile, File
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator
import uvicorn
import traceback
import io

from pii_detector import PIIDetector
from anonymizer import PIIAnonymizer
from anonymizer import (
    extract_text_from_bytes,
    create_docx_bytes_from_text,
    anonymize_docx_bytes,
    anonymize_pdf_bytes,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global instances
pii_detector: Optional[PIIDetector] = None
pii_anonymizer: Optional[PIIAnonymizer] = None


# ============================================================================
# Pydantic Models
# ============================================================================

class AnalyzeRequest(BaseModel):
    """Request model for PII analysis endpoint."""
    text: str = Field(..., min_length=1, max_length=10000, description="Text to analyze")
    language: str = Field(default="en", description="Language code")
    
    @field_validator('text')
    @classmethod
    def text_not_empty(cls, v):
        """Validate that text is not just whitespace."""
        if not v or not v.strip():
            raise ValueError('Text cannot be empty or whitespace only')
        return v


class AnonymizeRequest(BaseModel):
    """Request model for PII anonymization endpoint."""
    text: str = Field(..., min_length=1, max_length=10000, description="Text to anonymize")
    entities: List[Dict[str, Any]] = Field(..., description="Detected entities to anonymize")
    language: str = Field(default="en", description="Language code")
    
    @field_validator('text')
    @classmethod
    def text_not_empty(cls, v):
        """Validate that text is not just whitespace."""
        if not v or not v.strip():
            raise ValueError('Text cannot be empty or whitespace only')
        return v


class DetectedEntity(BaseModel):
    """Model for a detected PII entity."""
    entity_type: str
    start: int
    end: int
    score: float
    text: str


class AnalyzeResponse(BaseModel):
    """Response model for PII analysis endpoint."""
    status: str
    detected_entities: List[DetectedEntity]
    entity_count: int
    message: str


class AnonymizeResponse(BaseModel):
    """Response model for PII anonymization endpoint."""
    status: str
    original_text: str
    anonymized_text: str
    replacements: List[Dict[str, Any]]
    entity_summary: Dict[str, int]
    message: str


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""
    status: str
    message: str
    version: str


# ============================================================================
# Lifespan Context Manager
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application lifecycle - startup and shutdown.
    
    Startup: Initialize detector and anonymizer
    Shutdown: Cleanup resources
    """
    global pii_detector, pii_anonymizer
    
    # Startup
    logger.info("Starting PII Shield backend...")
    try:
        pii_detector = PIIDetector()
        pii_anonymizer = PIIAnonymizer()
        logger.info("PII Shield backend initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing backend: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down PII Shield backend...")
    pii_detector = None
    pii_anonymizer = None
    logger.info("PII Shield backend shutdown complete")


# ============================================================================
# FastAPI Application
# ============================================================================

app = FastAPI(
    title="PII Shield",
    description="Adaptive Intelligent Redaction System for PII Protection",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS for Chrome extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact extension origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# Middleware
# ============================================================================

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log incoming requests and responses."""
    logger.info(f"Incoming request: {request.method} {request.url.path}")
    
    try:
        response = await call_next(request)
        logger.info(f"Response status: {response.status_code}")
        return response
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        raise


# ============================================================================
# Exception Handlers
# ============================================================================

@app.exception_handler(ValueError)
async def value_error_exception_handler(request: Request, exc: ValueError):
    """Handle validation errors."""
    logger.error(f"Validation error: {str(exc)}")
    return JSONResponse(
        status_code=400,
        content={
            "status": "error",
            "error": "Validation Error",
            "message": str(exc),
            "request_path": str(request.url.path)
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions."""
    logger.error(f"Unexpected error: {str(exc)}\n{traceback.format_exc()}")
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "error": "Internal Server Error",
            "message": "An unexpected error occurred",
            "request_path": str(request.url.path)
        }
    )


# ============================================================================
# Endpoints
# ============================================================================

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        HealthResponse: Status and version information
    """
    try:
        return {
            "status": "healthy",
            "message": "PII Shield backend is running",
            "version": "1.0.0"
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Health check failed")


@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze_pii(request: AnalyzeRequest):
    """
    Analyze text for PII entities.
    
    This endpoint detects various types of PII including:
    - Person names
    - Email addresses
    - Phone numbers
    - Locations
    - Aadhaar numbers
    - PAN numbers
    - Passport numbers
    - Mobile numbers
    
    Args:
        request: AnalyzeRequest containing text and language
        
    Returns:
        AnalyzeResponse: List of detected entities with confidence scores
        
    Raises:
        HTTPException: If analysis fails
    """
    try:
        logger.info(f"Analyzing text for PII: {len(request.text)} characters")
        
        # Validate detector is initialized
        if pii_detector is None:
            logger.error("PII detector not initialized")
            raise HTTPException(status_code=500, detail="Detector not initialized")
        
        # Analyze text
        entities = pii_detector.analyze(
            text=request.text,
            language=request.language
        )
        
        logger.info(f"Found {len(entities)} PII entities")
        
        return {
            "status": "success",
            "detected_entities": entities,
            "entity_count": len(entities),
            "message": f"Analysis complete. Found {len(entities)} PII entities."
        }
        
    except ValueError as e:
        logger.error(f"Validation error in analyze: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error analyzing text: {str(e)}\n{traceback.format_exc()}")
        raise HTTPException(status_code=500, detail="Error analyzing text")


@app.post("/anonymize", response_model=AnonymizeResponse)
async def anonymize_pii(request: AnonymizeRequest):
    """
    Anonymize detected PII entities in text.
    
    This endpoint replaces detected PII with realistic synthetic values.
    It maintains consistency - same PII is replaced with same synthetic value.
    
    Args:
        request: AnonymizeRequest containing text and detected entities
        
    Returns:
        AnonymizeResponse: Anonymized text and replacement details
        
    Raises:
        HTTPException: If anonymization fails
    """
    try:
        logger.info(f"Anonymizing {len(request.entities)} entities")
        
        # Validate anonymizer is initialized
        if pii_anonymizer is None:
            logger.error("PII anonymizer not initialized")
            raise HTTPException(status_code=500, detail="Anonymizer not initialized")
        
        # Anonymize text
        anonymized_text, report = pii_anonymizer.anonymize(
            text=request.text,
            entities=request.entities
        )
        
        logger.info(f"Anonymization complete")
        
        return {
            "status": "success",
            "original_text": request.text,
            "anonymized_text": anonymized_text,
            "replacements": report["replacements"],
            "entity_summary": dict(report["entity_summary"]),
            "message": f"Anonymization complete. {len(request.entities)} entities replaced."
        }
        
    except ValueError as e:
        logger.error(f"Validation error in anonymize: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error anonymizing text: {str(e)}\n{traceback.format_exc()}")
        raise HTTPException(status_code=500, detail="Error anonymizing text")


@app.get("/entities")
async def get_supported_entities():
    """
    Get list of supported PII entity types.
    
    Returns:
        Dictionary containing list of supported entities
    """
    try:
        if pii_detector is None:
            raise HTTPException(status_code=500, detail="Detector not initialized")
        
        entities = pii_detector.get_supported_entities()
        
        return {
            "status": "success",
            "supported_entities": entities,
            "count": len(entities)
        }
    except Exception as e:
        logger.error(f"Error fetching supported entities: {str(e)}")
        raise HTTPException(status_code=500, detail="Error fetching supported entities")


@app.post('/document-anonymize')
async def document_anonymize(file: UploadFile = File(...)):
    """
    Upload a document (txt, docx, pdf). The server extracts text, detects PII,
    anonymizes it, and returns an anonymized document payload for preview and download.
    - .txt -> returns anonymized .txt in base64
    - .docx -> returns anonymized .docx in base64 (if python-docx installed)
    - .pdf -> returns anonymized .txt in base64 (extracted text only)
    """
    try:
        if pii_detector is None or pii_anonymizer is None:
            raise HTTPException(status_code=500, detail='Backend not ready')

        contents = await file.read()
        filename = file.filename or 'uploaded'
        lower = filename.lower()

        import base64

        # For .txt files
        if lower.endswith('.txt') or (not lower.endswith('.docx') and not lower.endswith('.pdf')):
            extracted = extract_text_from_bytes(contents, filename)
            if not extracted or extracted.strip() == '':
                raise HTTPException(status_code=400, detail='Could not extract text from document')
            
            entities = pii_detector.analyze(text=extracted, language='en')
            pii_anonymizer.reset_mappings()
            anonymized_text, report = pii_anonymizer.anonymize(text=extracted, entities=entities)
            
            out_bytes = anonymized_text.encode('utf-8')
            file_base64 = base64.b64encode(out_bytes).decode('utf-8')
            mimetype = 'text/plain'
            out_filename = f"anonymized_{filename}" if lower.endswith('.txt') else f"anonymized_{filename}.txt"
            replacements = []
            
            # Map report replacements
            mapping_report = pii_anonymizer.get_mapping_report()
            detailed_mappings = mapping_report["detailed_mappings"]
            val_to_type = {}
            for etype, vals in pii_anonymizer.entity_type_mapping.items():
                for val in vals:
                    val_to_type[val] = etype
            for orig, synth in detailed_mappings.items():
                replacements.append({
                    "original": orig,
                    "synthetic": synth,
                    "entity_type": val_to_type.get(orig, "UNKNOWN")
                })
        
        elif lower.endswith('.docx'):
            try:
                # Do in-place anonymization
                anon_bytes, replacements, anonymized_text = anonymize_docx_bytes(
                    contents, pii_anonymizer, pii_detector
                )
                file_base64 = base64.b64encode(anon_bytes).decode('utf-8')
                mimetype = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
                out_filename = f"anonymized_{filename}"
                extracted = extract_text_from_bytes(contents, filename)
            except Exception as e:
                logger.error(f"In-place DOCX anonymization failed, falling back: {str(e)}")
                # Fallback to plain text
                extracted = extract_text_from_bytes(contents, filename)
                entities = pii_detector.analyze(text=extracted, language='en')
                pii_anonymizer.reset_mappings()
                anonymized_text, report = pii_anonymizer.anonymize(text=extracted, entities=entities)
                docx_bytes = create_docx_bytes_from_text(anonymized_text)
                if docx_bytes is not None:
                    file_base64 = base64.b64encode(docx_bytes).decode('utf-8')
                    mimetype = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
                    out_filename = f"anonymized_{filename}"
                else:
                    file_base64 = base64.b64encode(anonymized_text.encode('utf-8')).decode('utf-8')
                    mimetype = 'text/plain'
                    out_filename = f"anonymized_{filename}.txt"
                replacements = []
                # Map report replacements
                mapping_report = pii_anonymizer.get_mapping_report()
                detailed_mappings = mapping_report["detailed_mappings"]
                val_to_type = {}
                for etype, vals in pii_anonymizer.entity_type_mapping.items():
                    for val in vals:
                        val_to_type[val] = etype
                for orig, synth in detailed_mappings.items():
                    replacements.append({
                        "original": orig,
                        "synthetic": synth,
                        "entity_type": val_to_type.get(orig, "UNKNOWN")
                    })
                    
        elif lower.endswith('.pdf'):
            try:
                # Do in-place anonymization
                anon_bytes, replacements, anonymized_text = anonymize_pdf_bytes(
                    contents, pii_anonymizer, pii_detector
                )
                file_base64 = base64.b64encode(anon_bytes).decode('utf-8')
                mimetype = 'application/pdf'
                out_filename = f"anonymized_{filename}"
                extracted = extract_text_from_bytes(contents, filename)
            except Exception as e:
                logger.error(f"In-place PDF anonymization failed, falling back: {str(e)}")
                # Fallback to plain text
                extracted = extract_text_from_bytes(contents, filename)
                entities = pii_detector.analyze(text=extracted, language='en')
                pii_anonymizer.reset_mappings()
                anonymized_text, report = pii_anonymizer.anonymize(text=extracted, entities=entities)
                file_base64 = base64.b64encode(anonymized_text.encode('utf-8')).decode('utf-8')
                mimetype = 'text/plain'
                out_filename = f"anonymized_{filename}.txt"
                replacements = []
                # Map report replacements
                mapping_report = pii_anonymizer.get_mapping_report()
                detailed_mappings = mapping_report["detailed_mappings"]
                val_to_type = {}
                for etype, vals in pii_anonymizer.entity_type_mapping.items():
                    for val in vals:
                        val_to_type[val] = etype
                for orig, synth in detailed_mappings.items():
                    replacements.append({
                        "original": orig,
                        "synthetic": synth,
                        "entity_type": val_to_type.get(orig, "UNKNOWN")
                    })

        return {
            "status": "success",
            "original_text": extracted,
            "anonymized_text": anonymized_text,
            "file_base64": file_base64,
            "mimetype": mimetype,
            "filename": out_filename,
            "replacements": replacements
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing document: {str(e)}\n{traceback.format_exc()}")
        raise HTTPException(status_code=500, detail='Error processing document')


# ============================================================================
# Root Endpoint
# ============================================================================

@app.get("/")
async def root():
    """
    Root endpoint with API information.
    """
    return {
        "name": "PII Shield",
        "description": "Adaptive Intelligent Redaction System for PII Protection",
        "version": "1.0.0",
        "documentation": "/docs",
        "endpoints": {
            "health": "/health",
            "analyze": "/analyze",
            "anonymize": "/anonymize",
                "entities": "/entities",
                "document_anonymize": "/document-anonymize"
        }
    }


# ============================================================================
# Main Entry Point
# ============================================================================

if __name__ == "__main__":
    logger.info("Starting PII Shield FastAPI server...")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
        reload=False
    )
