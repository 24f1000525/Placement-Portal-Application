from controllers.database import db
from flask_security import UserMixin, RoleMixin

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    roles = db.relationship('Role', secondary='user_roles')

    active = db.Column(db.Boolean(), default=True)
    fs_uniquifier = db.Column(db.String(255), unique=True, nullable=False)
    fs_token_uniquifier = db.Column(db.String(255), unique=True, nullable=False)
    # Relationships
    student = db.relationship('Student', backref='user', uselist=False)
    company = db.relationship('Company', backref='user', uselist=False)

class Role(db.Model, RoleMixin):
    id = db.Column(db.Integer(), primary_key=True)
    name = db.Column(db.String(80), unique=True)
    description = db.Column(db.String(255))

class UserRoles(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    user_id = db.Column(db.Integer(), db.ForeignKey('user.id', ondelete='CASCADE'))
    role_id = db.Column(db.Integer(), db.ForeignKey('role.id', ondelete='CASCADE'))

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False,unique=True)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)
    roll_number = db.Column(db.String(20), unique=True, nullable=False)
    branch = db.Column(db.String(80), nullable=False)
    year_of_study = db.Column(db.Integer, nullable=False)
    cgpa = db.Column(db.Float, nullable=False)
    phone_number = db.Column(db.String(15), nullable=False)
    resume_link = db.Column(db.String(255), nullable=True)
    skills = db.Column(db.String(255), nullable=True)
    address = db.Column(db.String(255), nullable=True)
    dob = db.Column(db.Date, nullable=True)
    is_blacklisted = db.Column(db.Boolean, default=False)

    # Relationships
    applications = db.relationship('Application', backref='student')

    

class Company(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    company_name = db.Column(db.String(80), nullable=False)
    hr_name = db.Column(db.String(80), nullable=False)
    hr_email = db.Column(db.String(120), unique=True, nullable=False)
    hr_phone=db.Column(db.String(15), nullable=False)
    website = db.Column(db.String(255), nullable=True)
    description = db.Column(db.Text, nullable=True)
    address = db.Column(db.String(255), nullable=True)
    approval_status = db.Column(db.String(20), default='Pending')  # Pending, Approved, Rejected
    is_blacklisted = db.Column(db.Boolean, default=False)
    # Relationships
    placement_drives = db.relationship('PlacementDrive', backref='company')

    


class PlacementDrive(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=False)
    job_title = db.Column(db.String(80), nullable=False)
    job_description = db.Column(db.Text, nullable=True)
    location = db.Column(db.String(255), nullable=True)
    salary_package = db.Column(db.String(80), nullable=True)
    job_type = db.Column(db.String(20), nullable=True)  # Full-time, Internship, etc.
    vacancies = db.Column(db.Integer, nullable=False)
    application_deadline = db.Column(db.Date, nullable=False)
    interview_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(20), default='Open')  # Open, Closed, Completed
    # Relationships
    applications = db.relationship('Application', backref='placement_drive')
    drive_eligibility = db.relationship('DriveEligibility', backref='placement_drive', uselist=False)

class DriveEligibility(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    placement_drive_id = db.Column(db.Integer, db.ForeignKey('placement_drive.id'), nullable=False,unique=True)
    min_cgpa = db.Column(db.Float, nullable=False)
    graduating_year = db.Column(db.Integer, nullable=False)
    backlog_allowed = db.Column(db.Boolean, default=True)
    min_percentage = db.Column(db.Float, nullable=True)  # Optional field for percentage criteria 
    #Relationships
    eligible_branches = db.relationship('EligibleBranch', backref='drive_eligibility')

class EligibleBranch(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    drive_eligibility_id = db.Column(db.Integer, db.ForeignKey('drive_eligibility.id'), nullable=False)
    branch_name = db.Column(db.String(80), nullable=False)

class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    placement_drive_id = db.Column(db.Integer, db.ForeignKey('placement_drive.id'), nullable=False)
    application_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='Applied')  # Applied, Shortlisted, Rejected, Selected
    remarks = db.Column(db.Text, nullable=True)  # Optional field for remarks or feedback


class ExportJob(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    export_type = db.Column(db.String(30), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Queued')
    file_path = db.Column(db.String(255), nullable=True)
    error = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())
    completed_at = db.Column(db.DateTime, nullable=True)
    user = db.relationship('User', backref='export_jobs')
    
