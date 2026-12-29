"""Daily quality and freshness reporting, retryable and visible in Airflow."""
import os,json,urllib.request
from datetime import datetime,timedelta,timezone
from airflow import DAG
from airflow.operators.python import PythonOperator

def check_quality():
    url=os.environ.get("FININTEL_API_URL","http://backend:8000")+"/api/quality"
    with urllib.request.urlopen(urllib.request.Request(url,method="POST"),timeout=30) as r:
        result=json.load(r)
    print(result)
    if not result["passed"]: raise ValueError("Document integrity check failed")
    if not result["newest_transaction"]: raise ValueError("No ledger records")
    # Synthetic data can be old; report age but don't fail a deliberately historical dataset.
    age=(datetime.now(timezone.utc).date()-datetime.fromisoformat(result["newest_transaction"]).date()).days
    print(f"Ledger freshness: {age} days since newest transaction (demo; no production SLA)")
    return {**result,"age_days":age}

with DAG("finintel_daily_quality",start_date=datetime(2025,1,1),schedule="@daily",catchup=False,default_args={"retries":2,"retry_delay":timedelta(minutes=2)},tags=["finintel","quality"]) as dag:
    PythonOperator(task_id="validate_and_report_freshness",python_callable=check_quality)
