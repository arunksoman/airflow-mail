"""
failure_demo — a demo DAG that intentionally fails to trigger email notification.

Flow:  prepare  →  process  →  intentional_failure
                                      ↓
                              on_failure_callback → sends HTML email
"""

from __future__ import annotations

from datetime import datetime

from airflow.decorators import dag, task

from notify import send_failure_notification


@dag(
    dag_id="failure_demo",
    description="Demo DAG that fails intentionally to test failure email notifications",
    start_date=datetime(2025, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["demo", "failure", "notification"],
    # DAG-level callback fires when any task in this DAG fails
    on_failure_callback=send_failure_notification,
)
def failure_demo():

    @task
    def prepare() -> dict:
        print("Step 1: Preparing data — this task succeeds.")
        return {"payload": [1, 2, 3], "status": "prepared"}

    @task
    def process(data: dict) -> dict:
        print(f"Step 2: Processing {data} — this task also succeeds.")
        return {"processed": True, "count": len(data["payload"])}

    @task
    def intentional_failure(result: dict) -> None:
        print(f"Step 3: Received result: {result}")
        # ── This raises on purpose to demonstrate failure notification ──
        raise RuntimeError(
            "Intentional failure! This is a demo to test the email alert system. "
            f"Processed count was: {result['count']}"
        )

    raw = prepare()
    processed = process(raw)
    intentional_failure(processed)


failure_demo()
