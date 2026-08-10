from flask import Flask
from flask_security import Security
from flask_security.utils import hash_password
from flask_cors import CORS
from flask_restful import Api



from controllers.database import db
from controllers.config import config
from controllers.user_datastore import user_datastore

def create_app():
    app = Flask(__name__)
    app.config.from_object(config)

    # Initialize extensions
    db.init_app(app)
    security = Security(app, user_datastore)
    CORS(app)
    api = Api(app,prefix='/api')

    with app.app_context():
        # Create database tables if they don't exist
        db.create_all()

        admin_role = user_datastore.find_or_create_role(name='admin', description='Administrator')
        student_role = user_datastore.find_or_create_role(name='student', description='Student')
        company_role = user_datastore.find_or_create_role(name='company', description='Company')

        # Create an admin user if it doesn't exist
        if not user_datastore.find_user(email='admin@example.com'):
            user_datastore.create_user(
                username='admin', 
                email='admin@example.com', 
                password=hash_password('password'), 
                roles=[admin_role]
                )
        db.session.commit()

    return app,api

app, api = create_app()

from controllers.authentication_api import *
from controllers.crud_api import *
api.add_resource(LoginAPI, '/login')
api.add_resource(LogoutAPI, '/logout')
api.add_resource(RegisterAPI, '/register')
api.add_resource(CheckEmailAPI, '/check_email')
api.add_resource(CheckUsernameAPI, '/check_username')
api.add_resource(
    AdminDashboardAPI,
    "/admin/dashboard"
)

api.add_resource(
    AdminCompanyAPI,
    "/admin/companies/<int:company_id>"
)

api.add_resource(
    AdminDriveAPI,
    "/admin/drives/<int:drive_id>"
)

api.add_resource(
    AdminStudentAPI,
    "/admin/students/<int:student_id>"
)
api.add_resource(
    AdminStudentApplicationHistoryAPI,
    "/admin/students/<int:student_id>/applications"
)

api.add_resource(CompanyProfileAPI, "/company/profile")
api.add_resource(CompanyDashboardAPI, "/company/dashboard")
api.add_resource(CompanyDriveAPI, "/company/drives")
api.add_resource(CompanyDriveDetailAPI, "/company/drives/<int:drive_id>")
api.add_resource(
    CompanyApplicationAPI,
    "/company/applications/<int:application_id>"
)

api.add_resource(StudentProfileAPI, "/student/profile")
api.add_resource(StudentResumeAPI, "/student/resume")
api.add_resource(StudentDashboardAPI, "/student/dashboard")
api.add_resource(StudentApplicationAPI, "/student/drives/<int:drive_id>/apply")
api.add_resource(StudentExportAPI, "/student/exports")
api.add_resource(StudentExportStatusAPI, "/student/exports/<int:job_id>")
api.add_resource(CompanyExportAPI, "/company/exports")
api.add_resource(CompanyExportStatusAPI, "/company/exports/<int:job_id>")

if __name__ == '__main__':
    app.run(debug=True)
