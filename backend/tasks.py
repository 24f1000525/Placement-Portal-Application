import csv
import os
from datetime import date, datetime, timedelta
from io import StringIO

from celery.utils.log import get_task_logger
from sqlalchemy import func
from flask import current_app

from celery_app import celery
from controllers.database import db
from controllers.models import Application, Company, ExportJob, PlacementDrive, Student, User
from mail import send_email

logger = get_task_logger(__name__)


def _email(recipient, subject, html):
    try:
        send_email(recipient, subject, html)
        return True
    except Exception:
        logger.exception("Email could not be delivered to %s", recipient)
        return False


@celery.task(name="tasks.send_daily_reminders")
def send_daily_reminders():
    """Email students with upcoming deadlines and interviews (next 3 days)."""
    until = date.today() + timedelta(days=3)
    applications = Application.query.join(PlacementDrive).filter(
        PlacementDrive.interview_date.between(date.today(), until)
    ).all()
    recipients = set()
    for application in applications:
        drive, student = application.placement_drive, application.student
        recipients.add(student.user.email)
        _email(student.user.email, f"Interview reminder: {drive.job_title}",
               f"<h2>Interview reminder</h2><p>Your interview for <b>{drive.job_title}</b> at "
               f"<b>{drive.company.company_name}</b> is scheduled for {drive.interview_date:%d %b %Y}.</p>")

    drives = PlacementDrive.query.filter(PlacementDrive.status == "Open", PlacementDrive.application_deadline.between(date.today(), until)).all()
    for drive in drives:
        eligible = Student.query.filter(Student.is_blacklisted.is_(False)).all()
        for student in eligible:
            if student.cgpa < (drive.drive_eligibility.min_cgpa if drive.drive_eligibility else 0):
                continue
            if Application.query.filter_by(student_id=student.id, placement_drive_id=drive.id).first():
                continue
            recipients.add(student.user.email)
            _email(student.user.email, f"Application deadline reminder: {drive.job_title}",
                   f"<h2>Application deadline reminder</h2><p><b>{drive.job_title}</b> at "
                   f"<b>{drive.company.company_name}</b> closes on {drive.application_deadline:%d %b %Y}.</p>")
    return {"recipients": len(recipients)}


def _report_html(title, drives, applications):
    selected = sum(application.status == "Selected" for application in applications)
    return f"""<html><body><h1>{title}</h1><p>Generated {date.today():%d %B %Y}</p>
    <ul><li>Drives conducted: <b>{len(drives)}</b></li><li>Applications: <b>{len(applications)}</b></li>
    <li>Students selected: <b>{selected}</b></li><li>Selection rate: <b>{(selected / len(applications) * 100) if applications else 0:.1f}%</b></li></ul>
    <h2>Drive analytics</h2><table border='1' cellpadding='6'><tr><th>Company</th><th>Drive</th><th>Applications</th><th>Selected</th></tr>
    {''.join(f'<tr><td>{d.company.company_name}</td><td>{d.job_title}</td><td>{len(d.applications)}</td><td>{sum(a.status == "Selected" for a in d.applications)}</td></tr>' for d in drives)}</table></body></html>"""


@celery.task(name="tasks.send_monthly_reports")
def send_monthly_reports():
    today = date.today()
    start = (today.replace(day=1) - timedelta(days=1)).replace(day=1)
    end = today.replace(day=1) - timedelta(days=1)
    drives = PlacementDrive.query.filter(PlacementDrive.application_deadline.between(start, end)).all()
    applications = Application.query.filter(Application.application_date.between(start, end)).all()
    _email(current_app.config["ADMIN_REPORT_EMAIL"], "Monthly placement activity report", _report_html("Institute placement activity report", drives, applications))
    company_count = 0
    for company in Company.query.filter_by(approval_status="Approved").all():
        company_drives = [drive for drive in drives if drive.company_id == company.id]
        company_apps = [app for app in applications if app.placement_drive.company_id == company.id]
        _email(company.hr_email, "Monthly recruitment activity report", _report_html(f"{company.company_name} recruitment report", company_drives, company_apps))
        company_count += 1
    return {"company_reports": company_count}


@celery.task(name="tasks.generate_csv_export")
def generate_csv_export(job_id):
    job = ExportJob.query.get(job_id)
    if not job:
        return {"error": "Export job not found"}
    try:
        job.status = "Processing"; db.session.commit()
        buffer = StringIO(); writer = csv.writer(buffer)
        if job.export_type == "student":
            student = Student.query.filter_by(user_id=job.user_id).first()
            writer.writerow(["Student ID", "Company Name", "Drive Title", "Application Status", "Application Date", "Interview Date"])
            rows = Application.query.filter_by(student_id=student.id).all()
            for a in rows: writer.writerow([student.roll_number, a.placement_drive.company.company_name, a.placement_drive.job_title, a.status, a.application_date.isoformat(), a.placement_drive.interview_date.isoformat() if a.placement_drive.interview_date else ""])
        else:
            company = Company.query.filter_by(user_id=job.user_id).first()
            writer.writerow(["Student ID", "Student Name", "Drive Title", "Application Status", "Application Date", "Interview Date"])
            rows = Application.query.join(PlacementDrive).filter(PlacementDrive.company_id == company.id).all()
            for a in rows: writer.writerow([a.student.roll_number, f"{a.student.first_name} {a.student.last_name}", a.placement_drive.job_title, a.status, a.application_date.isoformat(), a.placement_drive.interview_date.isoformat() if a.placement_drive.interview_date else ""])
        export_dir = os.path.join(os.path.dirname(__file__), "static", "exports"); os.makedirs(export_dir, exist_ok=True)
        filename = f"{job.export_type}_history_{job.id}.csv"
        with open(os.path.join(export_dir, filename), "w", newline="", encoding="utf-8") as stream: stream.write(buffer.getvalue())
        job.status, job.file_path, job.completed_at = "Completed", f"/static/exports/{filename}", datetime.utcnow(); db.session.commit()
        download_url = f"{current_app.config['PUBLIC_BASE_URL']}{job.file_path}"
        logger.info("CSV export %s is available at %s", job.id, download_url)
        _email(job.user.email, "Your placement history export is ready", f"<p>Your CSV export is ready: <a href='{download_url}'>Download CSV</a>.</p>")
        return {"job_id": job.id, "file_path": job.file_path}
    except Exception as exc:
        db.session.rollback(); job.status, job.error = "Failed", str(exc); db.session.commit(); logger.exception("CSV export failed")
        return {"error": str(exc)}
