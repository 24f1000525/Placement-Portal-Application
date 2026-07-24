# Placement-Portal-Application
Placement Portal Application – V2 is a full-stack campus recruitment management system built using Flask, Vue.js, SQLite, Redis, and Celery. The platform streamlines the entire placement workflow by connecting students, companies, and the institute placement cell through a secure role-based application.

The system enables companies to register, create placement drives, manage applications, shortlist candidates, schedule interviews, and publish final results after admin approval. Students can create profiles, upload resumes, explore eligible placement drives, apply for jobs, and track their application status and placement history. The admin oversees the complete recruitment process by approving companies and placement drives, managing users, monitoring applications, generating reports, and maintaining placement statistics.

The application includes asynchronous background jobs for daily deadline reminders, automated monthly placement reports, and CSV export of student application history. Redis-based caching is used to optimize API performance and improve response times, while Celery handles scheduled and long-running tasks efficiently.

Features
🔐 Role-based authentication (Admin, Company, Student)
🏢 Company registration and approval workflow
🎯 Placement drive creation and management
👨‍🎓 Student registration, profile management, and resume upload
📄 Placement application tracking with status updates
✅ Eligibility validation and duplicate application prevention
🔍 Search and filtering for companies, students, and placement drives
📊 Admin dashboard with placement statistics and reports
📧 Automated daily reminders and monthly email reports
📁 Asynchronous CSV export using Celery
⚡ Redis caching for improved application performance
🗄️ Programmatic SQLite database creation using SQLAlchemy
Tech Stack
Backend: Flask, Flask-REST API, SQLAlchemy
Frontend: Vue.js, Bootstrap
Database: SQLite
Caching: Redis
Background Jobs: Celery + Redis
Authentication: Flask Security / JWT
Email & Notifications: SMTP / Google Chat Webhooks

This project demonstrates modern full-stack web development practices, including RESTful API design, role-based access control, asynchronous task processing, caching, database modelling, and scalable application architecture for campus placement management.
