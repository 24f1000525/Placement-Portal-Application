# Background services

Start Redis and MailHog:

```powershell
docker compose up -d
```

Install backend dependencies and use separate terminals for the API, Celery worker, and scheduler:

```powershell
cd backend
pip install -r requirements.txt
python app.py
# Windows: Celery's prefork worker pool is not supported reliably. Use solo.
celery -A celery_app.celery worker --pool=solo --loglevel=info
celery -A celery_app.celery beat --loglevel=info
```

MailHog's inbox is available at `http://localhost:8025`. The default local SMTP endpoint is `localhost:1025`. Configure `CELERY_BROKER_URL`, `REDIS_URL`, `MAIL_HOST`, `MAIL_PORT`, `MAIL_SENDER`, `ADMIN_REPORT_EMAIL`, and `PUBLIC_BASE_URL` in the environment for deployment. `PUBLIC_BASE_URL` defaults to `http://localhost:5000` and must be the externally reachable backend URL (for example, `https://api.example.com`).

Daily deadline/interview reminders run at 09:00 Asia/Kolkata. Monthly institute and company HTML reports run on day one at 08:00.
