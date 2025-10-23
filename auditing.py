# In auditing_api.py
import uuid
from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel

# Import our (mock) core logic
from src.claimrobustness.pipelines import run_full_audit

app = FastAPI(
    title="VeriGuard Auditing API",
    description="A tool to audit the robustness of claim-matching models against adversarial text attacks.",
)

# In-memory storage for job results (for this prototype)
job_results = {}

class AuditRequest(BaseModel):
    model_name: str = "sentence-transformers/all-mpnet-base-v2"
    dataset_name: str = "clef2021-checkthat-task2a--english"

def run_and_store_audit(job_id: str, model_name: str, dataset_name: str):
    """Wrapper function to run the audit and store the result."""
    results = run_full_audit(model_name, dataset_name)
    job_results[job_id] = results

@app.post("/audit/start", status_code=202)
async def start_audit(request: AuditRequest, background_tasks: BackgroundTasks):
    """
    Starts a new robustness audit. This is an asynchronous process.
    It immediately returns a job_id which you can use to check the status and get results.
    """
    job_id = str(uuid.uuid4())
    job_results[job_id] = {"status": "running"}
    
    background_tasks.add_task(
        run_and_store_audit, job_id, request.model_name, request.dataset_name
    )
    
    return {"message": "Audit started.", "job_id": job_id}

@app.get("/audit/status/{job_id}")
async def get_audit_status(job_id: str):
    """
    Check the status and retrieve the results of an audit job.
    """
    result = job_results.get(job_id)
    if not result:
        return {"error": "Job ID not found"}, 404
    return result