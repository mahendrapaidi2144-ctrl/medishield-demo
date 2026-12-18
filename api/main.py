"""MediShield Claims API (demo).
Patient uploads a doctor-visit report; the 'AI reviewer' gives a claim verdict.
In the full project this step calls an LLM (Bedrock / Azure OpenAI / Vertex AI).
Here a simple rule engine stands in, so the demo runs offline."""
import os, uuid
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

app = FastAPI(title="MediShield Claims API")
CLAIMS = Counter("medishield_claims_total", "Claims reviewed", ["verdict"])
LATENCY = Histogram("medishield_review_seconds", "Time to review a claim")
DB = {}

COVERED = ["fever", "fracture", "infection", "diabetes", "surgery", "x-ray", "blood test"]
EXCLUDED = ["cosmetic", "hair transplant", "teeth whitening", "spa"]

def ai_review(text: str):
    t = text.lower()
    if any(w in t for w in EXCLUDED):
        return "REJECTED", "Treatment is excluded under the policy."
    hits = [w for w in COVERED if w in t]
    if hits:
        return "APPROVED", f"Covered treatment found: {', '.join(hits)}."
    return "MANUAL_REVIEW", "Could not match the report to a covered treatment."

@app.get("/health")
def health():
    return {"status": "ok", "cloud": os.getenv("CLOUD_TARGET", "local")}

@app.post("/claims")
async def submit_claim(patient: str = Form(...), report: UploadFile = File(...)):
    with LATENCY.time():
        text = (await report.read()).decode(errors="ignore")
        verdict, reason = ai_review(text)
    cid = str(uuid.uuid4())[:8]
    DB[cid] = {"id": cid, "patient": patient, "file": report.filename, "verdict": verdict, "reason": reason}
    CLAIMS.labels(verdict).inc()
    return DB[cid]

@app.get("/claims")
def list_claims():
    return list(DB.values())

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
