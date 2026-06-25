"""Custom failure email notification — uses smtplib directly from env vars."""

import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

SMTP_HOST = os.environ.get("AIRFLOW__SMTP__SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("AIRFLOW__SMTP__SMTP_PORT", "587"))
SMTP_USER = os.environ.get("AIRFLOW__SMTP__SMTP_USER", "")
SMTP_PASSWORD = os.environ.get("AIRFLOW__SMTP__SMTP_PASSWORD", "")
SMTP_MAIL_FROM = os.environ.get("AIRFLOW__SMTP__SMTP_MAIL_FROM", SMTP_USER)
ALERT_EMAIL = os.environ.get("ALERT_EMAIL", "admin@example.com")


def _build_html(context: dict) -> str:
    ti = context.get("task_instance")
    dag_id = context["dag"].dag_id
    task_id = ti.task_id if ti else "unknown"
    run_id = context.get("run_id", "")
    exec_date = context.get("logical_date") or context.get("execution_date", "")
    exception = context.get("exception", "No exception captured")
    log_url = ti.log_url if ti else "#"

    return f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <style>
    body       {{ font-family: Arial, sans-serif; background: #f4f4f4; margin: 0; padding: 20px; }}
    .card      {{ background: #fff; border-radius: 8px; max-width: 640px; margin: auto;
                 box-shadow: 0 2px 8px rgba(0,0,0,.12); overflow: hidden; }}
    .header    {{ background: #c0392b; color: #fff; padding: 24px 32px; }}
    .header h1 {{ margin: 0; font-size: 22px; }}
    .header p  {{ margin: 4px 0 0; font-size: 13px; opacity: .85; }}
    .body      {{ padding: 28px 32px; }}
    table      {{ width: 100%; border-collapse: collapse; margin-bottom: 20px; }}
    td         {{ padding: 10px 12px; border-bottom: 1px solid #eee; font-size: 14px; }}
    td:first-child {{ color: #666; width: 160px; font-weight: 600; }}
    .error-box {{ background: #fff3f3; border-left: 4px solid #c0392b;
                 padding: 14px 16px; border-radius: 4px; font-family: monospace;
                 font-size: 13px; word-break: break-word; white-space: pre-wrap; }}
    .btn       {{ display: inline-block; background: #2980b9; color: #fff;
                 padding: 10px 22px; border-radius: 5px; text-decoration: none;
                 font-size: 14px; margin-top: 8px; }}
    .footer    {{ background: #f9f9f9; padding: 14px 32px; font-size: 12px; color: #999;
                 border-top: 1px solid #eee; }}
  </style>
</head>
<body>
<div class="card">
  <div class="header">
    <h1>&#9888; Airflow Task Failure</h1>
    <p>An Airflow task has failed and requires your attention.</p>
  </div>
  <div class="body">
    <table>
      <tr><td>DAG</td>        <td><strong>{dag_id}</strong></td></tr>
      <tr><td>Task</td>       <td>{task_id}</td></tr>
      <tr><td>Run ID</td>     <td>{run_id}</td></tr>
      <tr><td>Date</td>       <td>{exec_date}</td></tr>
      <tr><td>Retries</td>    <td>{ti.try_number - 1 if ti else 0}</td></tr>
    </table>

    <strong style="font-size:14px; color:#333;">Error Details</strong>
    <div class="error-box">{exception}</div>

    <br>
    <a class="btn" href="{log_url}">View Task Logs &rarr;</a>
  </div>
  <div class="footer">
    This alert was sent automatically by Apache Airflow &nbsp;|&nbsp;
    DAG: {dag_id} &nbsp;|&nbsp; Task: {task_id}
  </div>
</div>
</body>
</html>
"""


def send_failure_notification(context: dict) -> None:
    """on_failure_callback — sends a rich HTML failure email via smtplib."""
    dag_id = context["dag"].dag_id
    ti = context.get("task_instance")
    task_id = ti.task_id if ti else "unknown"

    subject = f"[Airflow FAILED] {dag_id} › {task_id}"
    html = _build_html(context)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = SMTP_MAIL_FROM
    msg["To"] = ALERT_EMAIL
    msg.attach(MIMEText(html, "html"))

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.ehlo()
        server.starttls()
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.sendmail(SMTP_MAIL_FROM, ALERT_EMAIL, msg.as_string())
