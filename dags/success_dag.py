"""
success_pipeline — a demo DAG that always completes successfully.

Flow:  extract  →  transform  →  load
"""

from __future__ import annotations

from datetime import datetime

from airflow.decorators import dag, task


@dag(
    dag_id="success_pipeline",
    description="Demo DAG that runs successfully end-to-end",
    start_date=datetime(2025, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["demo", "success"],
)
def success_pipeline():

    @task
    def extract() -> dict:
        data = {"values": [10, 20, 30, 40, 50], "source": "mock_api"}
        print(f"Extracted: {data}")
        return data

    @task
    def transform(raw: dict) -> dict:
        total = sum(raw["values"])
        result = {"total": total, "average": total / len(raw["values"]), "source": raw["source"]}
        print(f"Transformed: {result}")
        return result

    @task
    def load(result: dict) -> None:
        print("=" * 40)
        print("  LOAD COMPLETE")
        print(f"  Source  : {result['source']}")
        print(f"  Total   : {result['total']}")
        print(f"  Average : {result['average']}")
        print("=" * 40)

    raw = extract()
    processed = transform(raw)
    load(processed)


success_pipeline()
