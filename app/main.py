from fastapi import FastAPI
from pydantic import BaseModel, EmailStr  # pip install email-validator
from celery.result import AsyncResult
from app.celery_app import celery_app
from app.tasks import send_email, generate_report

app = FastAPI(title="Async Task Service")

class EmailIn(BaseModel):
    to: str
    subject: str

@app.post("/emails", status_code=202)
def queue_email(payload: EmailIn):
    task = send_email.delay(payload.to, payload.subject)
    return {"task_id": task.id}

@app.post("/reports/{report_id}", status_code=202)
def queue_report(report_id: int):
    task = generate_report.delay(report_id)
    return {"task_id": task.id}

@app.get("/tasks/{task_id}")
def task_status(task_id: str):
    res = AsyncResult(task_id, app=celery_app)
    return {
        "task_id": task_id,
        "state": res.state,
        "result": res.result if res.ready() else None,
        "progress": res.info if res.state == "PROGRESS" else None,
    }