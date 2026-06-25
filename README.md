# Airflow 3 Failure Notification Test

## Project Structure

```
airflow_notification_test/
├── docker-compose.yml     ← Airflow 3 + PostgreSQL
├── .env                   ← SMTP credentials (edit this)
└── dags/
    ├── notify.py          ← Custom HTML email callback
    ├── success_dag.py     ← Always passes
    └── failure_dag.py     ← Intentionally fails → sends email
```

## How to start

**1. Edit `.env`** — fill in your real SMTP credentials:

```
SMTP_USER=your-gmail@gmail.com
SMTP_PASSWORD=your-16-char-app-password   # Gmail App Password, not account password
SMTP_MAIL_FROM=your-gmail@gmail.com
ALERT_EMAIL=recipient@example.com
```

**2. Start the stack:**

```bash
docker compose up -d
```

**3. Open the UI:** `http://localhost:8080` — login: `admin` / `admin`

**4. Trigger DAGs manually** from the UI (or wait for `@daily` schedule).

## Email providers

The `.env` has three ready-to-uncomment blocks:

| Provider | Notes |
|---|---|
| **Gmail** | Requires App Password (2FA enabled) |
| **Outlook / Office 365** | Plain password works |
| **Mailtrap** | Safe sandbox — no real mail sent, great for initial testing |

## What the failure email looks like

The `notify.py` sends a styled HTML email with:

- DAG name, Task name, Run ID, Date, Retry count
- Red-bordered error box with the full exception message
- "View Task Logs →" button linking directly to the task log

## Airflow 3 note

Airflow 3.x removed the `webserver` command entirely. The UI and REST API are now served by `api-server` (FastAPI-based). The `docker-compose.yml` uses `command: api-server` accordingly.
