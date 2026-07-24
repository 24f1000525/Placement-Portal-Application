# 🎓 Placement Portal Application – V2

A full-stack **Placement Portal Application** that digitizes and streamlines the campus recruitment process for educational institutions. The platform enables **Admins**, **Companies**, and **Students** to efficiently manage placement activities through a secure, role-based system.

Built using **Flask**, **Vue.js**, **SQLite**, **Redis**, and **Celery**, the application automates company approvals, placement drive management, student applications, interview scheduling, notifications, and reporting.

---

## 🚀 Features

### 👨‍💼 Admin (Institute Placement Cell)
- Secure admin authentication
- Approve or reject company registrations
- Approve or reject placement drives
- Manage students, companies, and applications
- Blacklist or deactivate users and companies
- Search students and companies
- View placement statistics and reports
- Dashboard with placement insights

### 🏢 Company
- Register company profile
- Create and manage placement drives
- View applicants for each drive
- Shortlist candidates
- Update application status
- Schedule interviews
- Publish final selection results

### 👨‍🎓 Student
- Register and manage profile
- Upload resume
- Browse approved placement drives
- Eligibility-based drive filtering
- Apply for placement drives
- Track application status
- View placement history
- Export application history as CSV

---

## ✨ Key Functionalities

- 🔐 Role-Based Authentication (Admin, Company, Student)
- 📋 Placement Drive Management
- 📄 Student Application Tracking
- ✅ Eligibility Validation
- 🚫 Duplicate Application Prevention
- 🔍 Search & Filtering
- 📊 Placement Analytics Dashboard
- 📁 CSV Export (Async)
- 📧 Automated Email Notifications
- ⚡ Redis Caching
- 🔄 Background Task Processing using Celery

---

## ⚙️ Scheduled Background Jobs

### 📅 Daily Reminder Job
Automatically sends reminders to students about upcoming application deadlines via Email, SMS, or Google Chat Webhooks.

### 📈 Monthly Placement Report
Generates a monthly HTML placement report containing:
- Total placement drives conducted
- Student applications
- Selected students
- Overall placement statistics

The report is automatically emailed to the admin on the first day of every month.

### 📂 CSV Export
Students can export their complete placement application history. The export is processed asynchronously using Celery, and users receive a notification once the file is ready.

---

## 🛠️ Tech Stack

### Backend
- Flask
- Flask REST API
- SQLAlchemy
- Flask Authentication / JWT

### Frontend
- Vue.js
- Bootstrap

### Database
- SQLite

### Caching
- Redis

### Background Jobs
- Celery
- Redis

### Notifications
- SMTP Email
- Google Chat Webhooks

---

## 📌 Core Modules

- User Authentication
- Role-Based Access Control
- Company Management
- Placement Drive Management
- Student Profile Management
- Resume Upload
- Application Management
- Interview Scheduling
- Selection Management
- Reports & Analytics
- Search & Filtering
- Background Jobs
- Caching

---

## 📂 Project Structure

```
Placement-Portal-V2/
│
├── backend/
│   ├── models/
│   ├── controllers/
│   ├── routes/
│   ├── services/
│   ├── workers/
│   ├── config.py
│   └── app.py
│
├── frontend/
│   ├── src/
│   ├── components/
│   ├── views/
│   ├── router/
│   └── assets/
│
├── database/
├── static/
├── templates/
├── requirements.txt
└── README.md
```

---

## 📊 Application Workflow

```text
Company Registration
        │
        ▼
Admin Approval
        │
        ▼
Create Placement Drive
        │
        ▼
Admin Approval
        │
        ▼
Students View Eligible Drives
        │
        ▼
Apply for Drive
        │
        ▼
Company Reviews Applications
        │
        ▼
Shortlisting
        │
        ▼
Interview Scheduling
        │
        ▼
Final Selection
```

---

## 🔒 Authentication

- Admin Login
- Company Registration & Login
- Student Registration & Login
- Role-Based Authorization
- Protected REST APIs
- Secure Session/JWT Authentication

---

## 📈 Performance Optimizations

- Redis API Caching
- Cache Expiration
- Asynchronous Background Processing
- Optimized Database Queries
- Efficient REST API Design

---

## 🎯 Learning Outcomes

This project demonstrates:

- Full-Stack Web Development
- RESTful API Design
- Database Modelling with SQLAlchemy
- Authentication & Authorization
- Vue.js Component Architecture
- Redis Caching
- Celery Background Processing
- Scheduled Tasks
- File Export
- Email Automation
- Campus Recruitment Workflow Automation

---

## 👨‍💻 Developed By

**Prasun Kumar**

If you found this project useful, don't forget to ⭐ the repository!
