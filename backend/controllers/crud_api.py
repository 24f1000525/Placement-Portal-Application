import os
from datetime import date

from flask import current_app, jsonify, make_response, request
from flask_restful import Resource
from flask_security import auth_token_required, current_user, roles_required
from sqlalchemy import or_
from sqlalchemy.orm import joinedload, selectinload
from werkzeug.utils import secure_filename

from controllers.database import db
from controllers.models import (
    User,
    Student,
    Company,
    PlacementDrive,
    Application
)
from controllers.models import DriveEligibility, EligibleBranch
from controllers.models import ExportJob
from cache import delete_prefix, get as cache_get, set as cache_set



class AdminResource(Resource):
    method_decorators = [
        auth_token_required,
        roles_required("admin")
    ]


class CompanyResource(Resource):
    method_decorators = [auth_token_required, roles_required("company")]


class StudentResource(Resource):
    method_decorators = [auth_token_required, roles_required("student")]


def response_data(data, status_code=200):
    return make_response(jsonify(data), status_code)


def format_date(value):
    return value.isoformat() if value else None


def company_data(company):
    return {
        "id": company.id,
        "company_name": company.company_name,
        "hr_name": company.hr_name,
        "hr_email": company.hr_email,
        "hr_phone": company.hr_phone,
        "website": company.website,
        "description": company.description,
        "address": company.address,
        "approval_status": company.approval_status,
        "is_blacklisted": company.is_blacklisted,
        "active": company.user.active,
        "total_drives": len(company.placement_drives)
    }


def student_data(student):
    return {
        "id": student.id,
        "username": student.user.username,
        "name": f"{student.first_name} {student.last_name}",
        "roll_number": student.roll_number,
        "branch": student.branch,
        "year_of_study": student.year_of_study,
        "cgpa": student.cgpa,
        "email": student.user.email,
        "phone_number": student.phone_number,
        "skills": student.skills,
        "resume_link": student.resume_link,
        "is_blacklisted": student.is_blacklisted,
        "active": student.user.active,
        "total_applications": len(student.applications)
    }


def drive_data(drive):
    return {
        "id": drive.id,
        "company_id": drive.company_id,
        "company_name": drive.company.company_name,
        "job_title": drive.job_title,
        "job_description": drive.job_description,
        "location": drive.location,
        "salary_package": drive.salary_package,
        "job_type": drive.job_type,
        "vacancies": drive.vacancies,
        "application_deadline": format_date(
            drive.application_deadline
        ),
        "interview_date": format_date(drive.interview_date),
        "status": drive.status,
        "total_applications": len(drive.applications)
    }


def application_data(application):
    student = application.student
    drive = application.placement_drive

    return {
        "id": application.id,
        "student_id": student.id,
        "student_name": f"{student.first_name} {student.last_name}",
        "roll_number": student.roll_number,
        "skills": student.skills,
        "department": student.branch,
        "year_of_study": student.year_of_study,
        "cgpa": student.cgpa,
        "location": student.address,
        "drive_id": drive.id,
        "job_title": drive.job_title,
        "company_name": drive.company.company_name,
        "application_date": format_date(
            application.application_date
        ),
        "status": application.status,
        "remarks": application.remarks
    }


def student_drive_data(drive, student):
    data = drive_data(drive)
    eligibility = drive.drive_eligibility
    branches = [branch.branch_name for branch in eligibility.eligible_branches] if eligibility else []
    reasons = []
    if student.cgpa < eligibility.min_cgpa:
        reasons.append(f"Requires CGPA {eligibility.min_cgpa:g} or above")
    if student.year_of_study != eligibility.graduating_year:
        reasons.append(f"For graduating year {eligibility.graduating_year}")
    if branches and student.branch not in branches:
        reasons.append("Your branch is not eligible")
    data.update({
        "is_eligible": not reasons,
        "eligibility_reasons": reasons,
        "eligibility": {
            "min_cgpa": eligibility.min_cgpa,
            "graduating_year": eligibility.graduating_year,
            "eligible_branches": branches
        } if eligibility else None,
        "has_applied": Application.query.filter_by(
            student_id=student.id, placement_drive_id=drive.id
        ).first() is not None
    })
    return data


class StudentProfileAPI(StudentResource):

    def get(self):
        student = Student.query.filter_by(user_id=current_user.id).first()
        return response_data({
            "profile_complete": student is not None,
            "student": student_data(student) if student else None
        })

    def put(self):
        data = request.get_json(silent=True) or {}
        required = ["first_name", "last_name", "roll_number", "branch", "year_of_study", "cgpa", "phone_number"]
        missing = [field for field in required if data.get(field) in (None, "")]
        if missing:
            return response_data({"message": f"Missing required fields: {', '.join(missing)}."}, 400)

        student = Student.query.filter_by(user_id=current_user.id).first()
        is_new = student is None
        if not student:
            student = Student(user_id=current_user.id)
            db.session.add(student)

        try:
            for field in ["first_name", "last_name", "roll_number", "branch", "phone_number", "skills", "address"]:
                if field in data:
                    setattr(student, field, str(data[field]).strip() or None)
            student.year_of_study = int(data["year_of_study"])
            student.cgpa = float(data["cgpa"])
            if data.get("dob"):
                student.dob = date.fromisoformat(data["dob"])
            db.session.commit()
            delete_prefix(f"dashboard:student:{student.id}:")
            return response_data({"message": "Student profile saved.", "student": student_data(student)}, 201 if is_new else 200)
        except (TypeError, ValueError):
            db.session.rollback()
            return response_data({"message": "Check your academic details and date of birth."}, 400)
        except Exception:
            db.session.rollback()
            return response_data({"message": "Unable to save profile. Your roll number may already be in use."}, 400)


class StudentResumeAPI(StudentResource):

    def post(self):
        student = Student.query.filter_by(user_id=current_user.id).first()
        if not student:
            return response_data({"message": "Complete your student profile first."}, 403)
        resume = request.files.get("resume")
        if not resume or not resume.filename:
            return response_data({"message": "Choose a resume file to upload."}, 400)
        extension = os.path.splitext(secure_filename(resume.filename))[1].lower()
        if extension not in {".pdf", ".doc", ".docx"}:
            return response_data({"message": "Resume must be a PDF, DOC, or DOCX file."}, 400)
        upload_dir = os.path.join(current_app.static_folder, "uploads", "resumes")
        os.makedirs(upload_dir, exist_ok=True)
        filename = f"student_{student.id}_{date.today().strftime('%Y%m%d')}{extension}"
        resume.save(os.path.join(upload_dir, filename))
        student.resume_link = f"/static/uploads/resumes/{filename}"
        db.session.commit()
        delete_prefix(f"dashboard:student:{student.id}:")
        return response_data({"message": "Resume uploaded successfully.", "resume_link": student.resume_link})


class StudentDashboardAPI(StudentResource):

    def get(self):
        student = Student.query.filter_by(user_id=current_user.id).first()
        if not student:
            return response_data({"profile_complete": False, "student": None, "drives": [], "applications": []})

        search = request.args.get("search", "").strip()
        eligible_only = request.args.get("eligible_only", "false").lower() == "true"
        cache_key = f"dashboard:student:{student.id}:{search}:{eligible_only}"
        cached = cache_get(cache_key)
        if cached:
            return response_data(cached)
        drives = PlacementDrive.query.join(Company).options(
            joinedload(PlacementDrive.company),
            selectinload(PlacementDrive.applications),
            selectinload(PlacementDrive.drive_eligibility).selectinload(DriveEligibility.eligible_branches)
        ).filter(
            PlacementDrive.status == "Open",
            PlacementDrive.application_deadline >= date.today(),
            Company.approval_status == "Approved",
            Company.is_blacklisted.is_(False),
            Company.user.has(active=True)
        )
        if search:
            text = f"%{search}%"
            drives = drives.filter(or_(
                PlacementDrive.job_title.ilike(text), Company.company_name.ilike(text),
                PlacementDrive.location.ilike(text), PlacementDrive.job_type.ilike(text)
            ))
        drive_items = [student_drive_data(drive, student) for drive in drives.order_by(PlacementDrive.application_deadline.asc()).all()]
        if eligible_only:
            drive_items = [drive for drive in drive_items if drive["is_eligible"]]
        applications = Application.query.filter_by(student_id=student.id).join(PlacementDrive).options(
            joinedload(Application.placement_drive).joinedload(PlacementDrive.company)
        ).order_by(Application.application_date.desc()).all()
        payload = {
            "profile_complete": True,
            "student": student_data(student),
            "drives": drive_items,
            "applications": [application_data(application) for application in applications],
            "summary": {"open_drives": len(drive_items), "applications": len(applications), "selected": sum(item.status == "Selected" for item in applications)}
        }
        cache_set(cache_key, payload)
        return response_data(payload)

class StudentApplicationAPI(StudentResource):

    def post(self, drive_id):
        student = Student.query.filter_by(user_id=current_user.id).first()
        if not student:
            return response_data({"message": "Complete your student profile before applying."}, 403)
        if student.is_blacklisted:
            return response_data({"message": "Your account is not eligible to apply."}, 403)
        drive = PlacementDrive.query.join(Company).options(
            selectinload(PlacementDrive.drive_eligibility).selectinload(DriveEligibility.eligible_branches)
        ).filter(
            PlacementDrive.id == drive_id, PlacementDrive.status == "Open",
            PlacementDrive.application_deadline >= date.today(), Company.approval_status == "Approved",
            Company.is_blacklisted.is_(False), Company.user.has(active=True)
        ).first()
        if not drive:
            return response_data({"message": "Placement drive is not available."}, 404)
        eligibility = student_drive_data(drive, student)
        if not eligibility["is_eligible"]:
            return response_data({"message": "You do not meet this drive's eligibility criteria.", "reasons": eligibility["eligibility_reasons"]}, 403)
        if eligibility["has_applied"]:
            return response_data({"message": "You have already applied for this drive."}, 409)
        application = Application(student_id=student.id, placement_drive_id=drive.id, application_date=date.today(), status="Applied")
        db.session.add(application)
        db.session.commit()
        delete_prefix("dashboard:")
        return response_data({"message": "Application submitted successfully.", "application": application_data(application)}, 201)


class StudentExportAPI(StudentResource):
    def post(self):
        if not Student.query.filter_by(user_id=current_user.id).first():
            return response_data({"message": "Complete your profile before exporting history."}, 403)
        job = ExportJob(user_id=current_user.id, export_type="student", status="Queued")
        db.session.add(job); db.session.commit()
        from tasks import generate_csv_export
        generate_csv_export.delay(job.id)
        return response_data({"message": "Your CSV export has been queued. You will receive an email when it is ready.", "job_id": job.id, "status": job.status}, 202)


class StudentExportStatusAPI(StudentResource):
    def get(self, job_id):
        job = ExportJob.query.filter_by(id=job_id, user_id=current_user.id, export_type="student").first()
        if not job: return response_data({"message": "Export job not found."}, 404)
        return response_data({"id": job.id, "status": job.status, "file_path": job.file_path, "error": job.error})


def company_dashboard_data(company):
    drives = PlacementDrive.query.filter_by(company_id=company.id).order_by(
        PlacementDrive.id.desc()
    ).all()
    applications = Application.query.join(PlacementDrive).filter(
        PlacementDrive.company_id == company.id
    ).order_by(Application.application_date.desc()).all()

    return {
        "company": company_data(company),
        "summary": {
            "total_drives": len(drives),
            "open_drives": sum(drive.status == "Open" for drive in drives),
            "total_applications": len(applications),
            "shortlisted": sum(application.status == "Shortlisted" for application in applications),
            "selected": sum(application.status == "Selected" for application in applications)
        },
        "drives": [drive_data(drive) for drive in drives],
        "applications": [application_data(application) for application in applications]
    }


class CompanyProfileAPI(CompanyResource):

    def get(self):
        company = Company.query.filter_by(user_id=current_user.id).first()
        return response_data({
            "profile_complete": company is not None,
            "company": company_data(company) if company else None
        })

    def put(self):
        data = request.get_json(silent=True) or {}
        required_fields = ["company_name", "hr_name", "hr_email", "hr_phone"]
        missing = [field for field in required_fields if not str(data.get(field, "")).strip()]

        if missing:
            return response_data({"message": f"Missing required fields: {', '.join(missing)}."}, 400)

        company = Company.query.filter_by(user_id=current_user.id).first()
        is_new = company is None
        if not company:
            company = Company(user_id=current_user.id)
            db.session.add(company)

        for field in ["company_name", "hr_name", "hr_email", "hr_phone", "website", "description", "address"]:
            if field in data:
                setattr(company, field, str(data[field]).strip() or None)

        try:
            db.session.commit()
            return response_data({
                "message": "Company profile saved. It is pending admin approval.",
                "company": company_data(company)
            }, 201 if is_new else 200)
        except Exception:
            db.session.rollback()
            return response_data({"message": "Unable to save company profile. Ensure the HR email is unique."}, 400)


class CompanyDashboardAPI(CompanyResource):

    def get(self):
        company = Company.query.filter_by(user_id=current_user.id).first()
        if not company:
            return response_data({"profile_complete": False, "company": None})

        data = company_dashboard_data(company)
        data["profile_complete"] = True
        return response_data(data)


class CompanyExportAPI(CompanyResource):
    def post(self):
        if not Company.query.filter_by(user_id=current_user.id).first():
            return response_data({"message": "Complete your company profile before exporting history."}, 403)
        job = ExportJob(user_id=current_user.id, export_type="company", status="Queued")
        db.session.add(job); db.session.commit()
        from tasks import generate_csv_export
        generate_csv_export.delay(job.id)
        return response_data({"message": "Your CSV export has been queued. You will receive an email when it is ready.", "job_id": job.id, "status": job.status}, 202)


class CompanyExportStatusAPI(CompanyResource):
    def get(self, job_id):
        job = ExportJob.query.filter_by(id=job_id, user_id=current_user.id, export_type="company").first()
        if not job: return response_data({"message": "Export job not found."}, 404)
        return response_data({"id": job.id, "status": job.status, "file_path": job.file_path, "error": job.error})


class CompanyDriveAPI(CompanyResource):

    def post(self):
        company = Company.query.filter_by(user_id=current_user.id).first()
        if not company:
            return response_data({"message": "Complete your company profile first."}, 403)
        if company.approval_status != "Approved" or company.is_blacklisted:
            return response_data({"message": "Your company must be approved by an admin before creating drives."}, 403)

        data = request.get_json(silent=True) or {}
        required = ["job_title", "vacancies", "application_deadline", "min_cgpa", "graduating_year"]
        missing = [field for field in required if data.get(field) in (None, "")]
        if missing:
            return response_data({"message": f"Missing required fields: {', '.join(missing)}."}, 400)

        try:
            drive = PlacementDrive(
                company_id=company.id,
                job_title=str(data["job_title"]).strip(),
                job_description=data.get("job_description"),
                location=data.get("location"),
                salary_package=data.get("salary_package"),
                job_type=data.get("job_type", "Full-time"),
                vacancies=int(data["vacancies"]),
                application_deadline=date.fromisoformat(data["application_deadline"]),
                interview_date=date.fromisoformat(data["interview_date"]) if data.get("interview_date") else None,
                status="Open"
            )
            db.session.add(drive)
            db.session.flush()
            eligibility = DriveEligibility(
                placement_drive_id=drive.id,
                min_cgpa=float(data["min_cgpa"]),
                graduating_year=int(data["graduating_year"]),
                backlog_allowed=bool(data.get("backlog_allowed", True)),
                min_percentage=float(data["min_percentage"]) if data.get("min_percentage") else None
            )
            db.session.add(eligibility)
            db.session.flush()
            for branch in data.get("eligible_branches", []):
                if str(branch).strip():
                    db.session.add(EligibleBranch(drive_eligibility_id=eligibility.id, branch_name=str(branch).strip()))
            db.session.commit()
            delete_prefix("dashboard:")
            return response_data({"message": "Placement drive created successfully.", "drive": drive_data(drive)}, 201)
        except (TypeError, ValueError):
            db.session.rollback()
            return response_data({"message": "Check the drive dates and numeric fields."}, 400)
        except Exception:
            db.session.rollback()
            return response_data({"message": "Unable to create placement drive."}, 500)


class CompanyDriveDetailAPI(CompanyResource):
    def _get_drive(self, drive_id):
        company = Company.query.filter_by(user_id=current_user.id).first()
        if not company:
            return None, None
        drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first()
        return company, drive

    def patch(self, drive_id):
        company, drive = self._get_drive(drive_id)
        if not company:
            return response_data({"message": "Complete your company profile first."}, 403)
        if not drive:
            return response_data({"message": "Placement drive not found."}, 404)
        data = request.get_json(silent=True) or {}
        if data.get("action") == "close":
            drive.status = "Closed"
        else:
            editable = {"job_title", "job_description", "location", "salary_package", "job_type"}
            for field in editable:
                if field in data:
                    setattr(drive, field, str(data[field]).strip() or None)
            if "vacancies" in data:
                drive.vacancies = int(data["vacancies"])
                if drive.vacancies < 1:
                    return response_data({"message": "Vacancies must be at least one."}, 400)
            if "application_deadline" in data:
                drive.application_deadline = date.fromisoformat(data["application_deadline"])
            if "interview_date" in data:
                drive.interview_date = date.fromisoformat(data["interview_date"]) if data["interview_date"] else None
        try:
            db.session.commit()
            delete_prefix("dashboard:")
            return response_data({"message": "Placement drive closed." if data.get("action") == "close" else "Placement drive updated.", "drive": drive_data(drive)})
        except (TypeError, ValueError):
            db.session.rollback()
            return response_data({"message": "Check the drive dates and vacancies."}, 400)
        except Exception:
            db.session.rollback()
            return response_data({"message": "Unable to update placement drive."}, 500)

    def delete(self, drive_id):
        company, drive = self._get_drive(drive_id)
        if not company:
            return response_data({"message": "Complete your company profile first."}, 403)
        if not drive:
            return response_data({"message": "Placement drive not found."}, 404)
        drive.status = "Closed"
        try:
            db.session.commit()
            delete_prefix("dashboard:")
            return response_data({"message": "Placement drive removed and closed."})
        except Exception:
            db.session.rollback()
            return response_data({"message": "Unable to remove placement drive."}, 500)


class CompanyApplicationAPI(CompanyResource):

    def patch(self, application_id):
        company = Company.query.filter_by(user_id=current_user.id).first()
        if not company:
            return response_data({"message": "Complete your company profile first."}, 403)
        application = Application.query.join(PlacementDrive).filter(
            Application.id == application_id,
            PlacementDrive.company_id == company.id
        ).first()
        if not application:
            return response_data({"message": "Application not found."}, 404)

        data = request.get_json(silent=True) or {}
        status = data.get("status")
        allowed_statuses = {"Applied", "Shortlisted", "Rejected", "Selected"}
        if status not in allowed_statuses:
            return response_data({"message": "Status must be Applied, Shortlisted, Rejected, or Selected."}, 400)

        application.status = status
        application.remarks = data.get("remarks", application.remarks)
        try:
            db.session.commit()
            delete_prefix("dashboard:")
            return response_data({"message": "Application status updated.", "application": application_data(application)})
        except Exception:
            db.session.rollback()
            return response_data({"message": "Unable to update application."}, 500)


class AdminDashboardAPI(AdminResource):

    def get(self):
        limit = min(max(request.args.get("limit", 10, type=int), 1), 100)

        company_search = request.args.get("company", "").strip()
        student_search = request.args.get("student", "").strip()

        companies_query = Company.query.options(
            joinedload(Company.user),
            selectinload(Company.placement_drives)
        )

        if company_search:
            search_text = f"%{company_search}%"

            companies_query = companies_query.filter(
                or_(
                    Company.company_name.ilike(search_text),
                    Company.hr_name.ilike(search_text),
                    Company.hr_email.ilike(search_text),
                    Company.description.ilike(search_text)
                )
            )

        students_query = Student.query.join(
            User, Student.user_id == User.id
        ).options(
            joinedload(Student.user),
            selectinload(Student.applications)
        )

        if student_search:
            search_text = f"%{student_search}%"

            students_query = students_query.filter(
                or_(
                    Student.first_name.ilike(search_text),
                    Student.last_name.ilike(search_text),
                    Student.roll_number.ilike(search_text),
                    Student.phone_number.ilike(search_text),
                    User.email.ilike(search_text)
                )
            )

        pending_companies_query = Company.query.options(
            joinedload(Company.user),
            selectinload(Company.placement_drives)
        ).filter(
            Company.approval_status == "Pending"
        ).order_by(
            Company.id.desc()
        )

        open_drives_query = PlacementDrive.query.options(
            joinedload(PlacementDrive.company),
            selectinload(PlacementDrive.applications)
        ).filter(
            PlacementDrive.status == "Open"
        ).order_by(
            PlacementDrive.application_deadline.asc()
        )

        applications_query = Application.query.options(
            joinedload(Application.student),
            joinedload(Application.placement_drive).joinedload(
                PlacementDrive.company
            )
        ).order_by(
            Application.application_date.desc()
        )

        companies = companies_query.order_by(
            Company.company_name.asc()
        ).limit(limit).all()

        students = students_query.order_by(
            Student.first_name.asc()
        ).limit(limit).all()

        pending_companies = pending_companies_query.limit(limit).all()
        open_drives = open_drives_query.limit(limit).all()
        applications = applications_query.limit(limit).all()

        return response_data({
            "summary": {
                "total_students": Student.query.count(),
                "total_companies": Company.query.count(),
                "total_job_postings": PlacementDrive.query.count(),
                "total_applications": Application.query.count(),
                "pending_companies": Company.query.filter_by(
                    approval_status="Pending"
                ).count(),
                "open_drives": PlacementDrive.query.filter_by(
                    status="Open"
                ).count(),
                "blacklisted_students": Student.query.filter_by(
                    is_blacklisted=True
                ).count(),
                "blacklisted_companies": Company.query.filter_by(
                    is_blacklisted=True
                ).count()
            },
            "pending_companies": [
                company_data(company)
                for company in pending_companies
            ],
            "open_drives": [
                drive_data(drive)
                for drive in open_drives
            ],
            "companies": [
                company_data(company)
                for company in companies
            ],
            "students": [
                student_data(student)
                for student in students
            ],
            "applications": [
                application_data(application)
                for application in applications
            ]
        })


class AdminCompanyAPI(AdminResource):

    def patch(self, company_id):
        company = Company.query.get(company_id)

        if not company:
            return response_data(
                {"message": "Company not found."},
                404
            )

        data = request.get_json(silent=True) or {}
        action = data.get("action", "").lower()

        if action == "approve":
            if company.is_blacklisted:
                return response_data(
                    {"message": "Blacklisted company cannot be approved."},
                    400
                )

            company.approval_status = "Approved"
            company.user.active = True
            message = "Company approved successfully."

        elif action == "deactivate":
            company.user.active = False
            message = "Company deactivated successfully."

        elif action == "activate":
            if company.is_blacklisted:
                return response_data(
                    {"message": "Remove blacklist status before activation."},
                    400
                )

            company.user.active = True
            message = "Company activated successfully."

        elif action == "blacklist":
            company.is_blacklisted = True
            company.user.active = False
            company.approval_status = "Rejected"
            message = "Company blacklisted successfully."

        else:
            return response_data(
                {"message": "Invalid company action."},
                400
            )

        try:
            db.session.commit()
            return response_data({
                "message": message,
                "company": company_data(company)
            })
        except Exception:
            db.session.rollback()
            return response_data(
                {"message": "Unable to update company."},
                500
            )

    def delete(self, company_id):
        company = Company.query.get(company_id)

        if not company:
            return response_data(
                {"message": "Company not found."},
                404
            )

        # Soft remove: preserves placement drives and applications.
        company.approval_status = "Rejected"
        company.user.active = False

        try:
            db.session.commit()
            return response_data({
                "message": "Company removed successfully."
            })
        except Exception:
            db.session.rollback()
            return response_data(
                {"message": "Unable to remove company."},
                500
            )


class AdminDriveAPI(AdminResource):

    def patch(self, drive_id):
        drive = PlacementDrive.query.get(drive_id)

        if not drive:
            return response_data(
                {"message": "Placement drive not found."},
                404
            )

        data = request.get_json(silent=True) or {}
        action = data.get("action", "").lower()

        if action == "approve":
            # Use the existing status column.
            drive.status = "Open"
            message = "Placement drive approved successfully."

        elif action == "close":
            drive.status = "Closed"
            message = "Placement drive closed successfully."

        else:
            return response_data(
                {"message": "Invalid drive action."},
                400
            )

        try:
            db.session.commit()
            return response_data({
                "message": message,
                "drive": drive_data(drive)
            })
        except Exception:
            db.session.rollback()
            return response_data(
                {"message": "Unable to update placement drive."},
                500
            )

    def delete(self, drive_id):
        drive = PlacementDrive.query.get(drive_id)

        if not drive:
            return response_data(
                {"message": "Placement drive not found."},
                404
            )

        # Soft remove: closes the drive and preserves applications.
        drive.status = "Closed"

        try:
            db.session.commit()
            return response_data({
                "message": "Placement drive removed successfully."
            })
        except Exception:
            db.session.rollback()
            return response_data(
                {"message": "Unable to remove placement drive."},
                500
            )


class AdminStudentAPI(AdminResource):

    def get(self, student_id):
        student = Student.query.options(
            joinedload(Student.user),
            selectinload(Student.applications).joinedload(Application.placement_drive).joinedload(PlacementDrive.company)
        ).get(student_id)
        if not student:
            return response_data({"message": "Student not found."}, 404)
        applications = sorted(student.applications, key=lambda application: application.application_date, reverse=True)
        return response_data({
            "student": student_data(student),
            "applications": [application_data(application) for application in applications]
        })

    def patch(self, student_id):
        student = Student.query.get(student_id)

        if not student:
            return response_data(
                {"message": "Student not found."},
                404
            )

        data = request.get_json(silent=True) or {}
        action = data.get("action", "").lower()

        if action == "deactivate":
            student.user.active = False
            message = "Student deactivated successfully."

        elif action == "activate":
            if student.is_blacklisted:
                return response_data(
                    {"message": "Remove blacklist status before activation."},
                    400
                )

            student.user.active = True
            message = "Student activated successfully."

        elif action == "blacklist":
            student.is_blacklisted = True
            student.user.active = False
            message = "Student blacklisted successfully."

        else:
            return response_data(
                {"message": "Invalid student action."},
                400
            )

        try:
            db.session.commit()
            return response_data({
                "message": message,
                "student": student_data(student)
            })
        except Exception:
            db.session.rollback()
            return response_data(
                {"message": "Unable to update student."},
                500
            )


class AdminStudentApplicationHistoryAPI(AdminStudentAPI):
    """Dedicated route used by the admin dashboard's student-history modal."""
    pass
