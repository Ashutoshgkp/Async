import time
from app.celery_app import celery_app

@celery_app.task(bind=True, autoretry_for=(Exception,),
                 retry_backoff=True, max_retries=3)
def send_email(self, to: str, subject: str):
    time.sleep(5)  # simulate SMTP call
    return {"to": to, "status": "sent"}

@celery_app.task(bind=True)
def generate_report(self, report_id: int):
    for i in range(1, 6):
        time.sleep(2)  # simulate work
        self.update_state(state="PROGRESS", meta={"step": i, "total": 5})
    return {"report_id": report_id, "url": f"/files/report_{report_id}.pdf"}