<script setup>
import { onMounted, ref } from "vue";
import { RouterLink, useRouter } from "vue-router";
import { useAuthStore } from "../stores/auth";


const router = useRouter();
const authStore = useAuthStore();

const API_BASE = "http://localhost:5000/api/admin";

const loading = ref(true);
const actionLoading = ref(false);
const errorMessage = ref("");
const selectedRecord = ref(null);
const selectedStudentHistory = ref(null);
const companySearch = ref("");
const studentSearch = ref("");

const dashboard = ref({
  summary: {
    total_students: 0,
    total_companies: 0,
    total_job_postings: 0,
    total_applications: 0,
    pending_companies: 0,
    open_drives: 0,
    blacklisted_students: 0,
    blacklisted_companies: 0
  },
  pending_companies: [],
  open_drives: [],
  companies: [],
  students: [],
  applications: []
});

function logout() {
  authStore.ClearAuthData();
  router.push("/");
}

function validateAdmin() {
  const role = authStore.getUserRole();

  if (role !== "admin") {
    alert("You are not authorized to access this page.");
    router.push("/");
    return false;
  }

  return true;
}

function authHeaders() {
  
  const token = authStore.getAuthToken();
  console.log("Auth Token:", token); // Debugging line to check the token value

  return {
    "Content-Type": "application/json",
    "Authentication-Token": token
  };
}

function formatDate(date) {
  if (!date) return "-";

  return new Intl.DateTimeFormat("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric"
  }).format(new Date(`${date}T00:00:00`));
}

function badgeClass(status) {
  const classes = {
    Pending: "text-bg-warning",
    Approved: "text-bg-success",
    Rejected: "text-bg-danger",
    Open: "text-bg-success",
    Closed: "text-bg-secondary",
    Completed: "text-bg-primary",
    Applied: "text-bg-secondary",
    Shortlisted: "text-bg-primary",
    Selected: "text-bg-success",
    Active: "text-bg-success",
    Deactivated: "text-bg-secondary",
    Blacklisted: "text-bg-danger"
  };

  return classes[status] || "text-bg-secondary";
}

function accountStatus(item) {
  if (item.is_blacklisted) return "Blacklisted";
  return item.active ? "Active" : "Deactivated";
}

function showDetails(title, record) {
  selectedRecord.value = { title, record };
}

function closeDetails() {
  selectedRecord.value = null;
}

async function showStudentHistory(student) {
  actionLoading.value = true;
  errorMessage.value = "";
  try {
    const response = await fetch(`${API_BASE}/students/${student.id}/applications`, { headers: authHeaders() });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.message || "Unable to load application history.");
    selectedStudentHistory.value = data;
  } catch (error) {
    errorMessage.value = error.message;
  } finally {
    actionLoading.value = false;
  }
}

async function fetchAdminDashboardData() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const params = new URLSearchParams();
    if (companySearch.value.trim()) params.set("company", companySearch.value.trim());
    if (studentSearch.value.trim()) params.set("student", studentSearch.value.trim());
    const query = params.toString();
    const response = await fetch(`${API_BASE}/dashboard${query ? `?${query}` : ""}`, {
      method: "GET",
      headers: authHeaders()
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      throw new Error(data.message || "Unable to load dashboard data.");
    }

    dashboard.value = data;
  } catch (error) {
    errorMessage.value = error.message;
  } finally {
    loading.value = false;
  }
}

function clearCompanySearch() {
  companySearch.value = "";
  fetchAdminDashboardData();
}

function clearStudentSearch() {
  studentSearch.value = "";
  fetchAdminDashboardData();
}

async function runAction(resource, id, action, message) {
  if (!confirm(message)) return;

  actionLoading.value = true;
  errorMessage.value = "";

  try {
    const isRemoveAction = action === "remove";

    const response = await fetch(`${API_BASE}/${resource}/${id}`, {
      method: isRemoveAction ? "DELETE" : "PATCH",
      headers: authHeaders(),
      ...(!isRemoveAction
        ? { body: JSON.stringify({ action }) }
        : {})
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      throw new Error(data.message || "Action failed.");
    }

    await fetchAdminDashboardData();
  } catch (error) {
    errorMessage.value = error.message;
  } finally {
    actionLoading.value = false;
  }
}

function approveCompany(company) {
  return runAction(
    "companies",
    company.id,
    "approve",
    `Approve ${company.company_name}?`
  );
}

function removeCompany(company) {
  return runAction(
    "companies",
    company.id,
    "remove",
    `Remove ${company.company_name}?`
  );
}

function deactivateCompany(company) {
  return runAction(
    "companies",
    company.id,
    "deactivate",
    `Deactivate ${company.company_name}?`
  );
}

function activateCompany(company) {
  return runAction(
    "companies",
    company.id,
    "activate",
    `Activate ${company.company_name}?`
  );
}

function blacklistCompany(company) {
  return runAction(
    "companies",
    company.id,
    "blacklist",
    `Blacklist ${company.company_name}?`
  );
}

function removeDrive(drive) {
  return runAction(
    "drives",
    drive.id,
    "remove",
    `Remove ${drive.job_title}?`
  );
}

function deactivateStudent(student) {
  return runAction(
    "students",
    student.id,
    "deactivate",
    `Deactivate ${student.name}?`
  );
}

function activateStudent(student) {
  return runAction(
    "students",
    student.id,
    "activate",
    `Activate ${student.name}?`
  );
}

function blacklistStudent(student) {
  return runAction(
    "students",
    student.id,
    "blacklist",
    `Blacklist ${student.name}?`
  );
}

onMounted(() => {
  if (validateAdmin()) {
    fetchAdminDashboardData();
  }
});
</script>

<template>
  <div class="bg-light min-vh-100">
    <nav class="navbar navbar-dark bg-primary">
      <div class="container">
        <RouterLink class="navbar-brand fw-bold" to="/">
          <img class="me-2" src="/graduate-hat.png" alt="TalentNest logo" style="width:2rem;height:2rem;object-fit:contain">
          TalentNest
          <span class="fw-normal opacity-75">Admin</span>
        </RouterLink>

        <div class="d-flex align-items-center gap-3">
          <span class="text-white small d-none d-sm-inline">
            Welcome, Admin
          </span>

          <button class="btn btn-sm btn-outline-light" @click="logout">
            Log out
          </button>
        </div>
      </div>
    </nav>

    <main class="container py-4 py-lg-5">
      <div class="mb-4">
        <h1 class="h2 fw-bold mb-1">Admin Dashboard</h1>
        <p class="text-secondary mb-0">
          Manage companies, students, drives, and applications.
        </p>
      </div>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary" role="status"></div>
        <p class="text-secondary mt-3">Loading dashboard data...</p>
      </div>

      <div v-else-if="errorMessage" class="alert alert-danger">
        {{ errorMessage }}
      </div>

      <template v-else>
        <section class="row g-3 mb-4">
          <div class="col-6 col-lg-3">
            <div class="card h-100 border-0 shadow-sm">
              <div class="card-body">
                <p class="text-secondary small fw-semibold mb-2">
                  TOTAL STUDENTS
                </p>
                <strong class="display-6 fw-bold">
                  {{ dashboard.summary.total_students }}
                </strong>
                <small class="d-block text-secondary mt-1">
                  Registered students
                </small>
              </div>
            </div>
          </div>

          <div class="col-6 col-lg-3">
            <div class="card h-100 border-0 shadow-sm">
              <div class="card-body">
                <p class="text-secondary small fw-semibold mb-2">
                  COMPANIES
                </p>
                <div class="d-flex align-items-end justify-content-between">
                  <strong class="display-6 fw-bold">
                    {{ dashboard.summary.total_companies }}
                  </strong>
                  <span class="badge text-bg-warning">
                    {{ dashboard.summary.pending_companies }} pending
                  </span>
                </div>
                <small class="d-block text-secondary mt-1">
                  Registered companies
                </small>
              </div>
            </div>
          </div>

          <div class="col-6 col-lg-3">
            <div class="card h-100 border-0 shadow-sm">
              <div class="card-body">
                <p class="text-secondary small fw-semibold mb-2">
                  JOB POSTINGS
                </p>
                <div class="d-flex align-items-end justify-content-between">
                  <strong class="display-6 fw-bold">
                    {{ dashboard.summary.total_job_postings }}
                  </strong>
                  <span class="badge text-bg-success">
                    {{ dashboard.summary.open_drives }} open
                  </span>
                </div>
                <small class="d-block text-secondary mt-1">
                  Placement drives
                </small>
              </div>
            </div>
          </div>

          <div class="col-6 col-lg-3">
            <div class="card h-100 border-0 shadow-sm">
              <div class="card-body">
                <p class="text-secondary small fw-semibold mb-2">
                  APPLICATIONS
                </p>
                <strong class="display-6 fw-bold">
                  {{ dashboard.summary.total_applications }}
                </strong>
                <small class="d-block text-secondary mt-1">
                  Student applications
                </small>
              </div>
            </div>
          </div>
        </section>

        <section class="row g-4 mb-4">
          <div class="col-lg-6">
            <div class="card border-0 shadow-sm h-100">
              <div class="card-header bg-white py-3">
                <h2 class="h5 mb-0">Company approvals</h2>
                <small class="text-secondary">
                  Newly registered companies awaiting review.
                </small>
              </div>

              <div class="table-responsive">
                <table class="table align-middle mb-0">
                  <thead class="table-light">
                    <tr>
                      <th class="ps-3">Company</th>
                      <th>HR Contact</th>
                      <th>Status</th>
                      <th class="text-end pe-3">Actions</th>
                    </tr>
                  </thead>

                  <tbody>
                    <tr
                      v-for="company in dashboard.pending_companies"
                      :key="company.id"
                    >
                      <td class="ps-3">
                        <strong>{{ company.company_name }}</strong>
                        <small class="d-block text-secondary">
                          {{ company.website || "-" }}
                        </small>
                      </td>

                      <td>
                        {{ company.hr_name }}
                        <small class="d-block text-secondary">
                          {{ company.hr_email }}
                        </small>
                      </td>

                      <td>
                        <span
                          class="badge"
                          :class="badgeClass(company.approval_status)"
                        >
                          {{ company.approval_status }}
                        </span>
                      </td>

                      <td class="text-end pe-3">
                        <button
                          class="btn btn-sm btn-success"
                          :disabled="actionLoading"
                          @click="approveCompany(company)"
                        >
                          Approve
                        </button>

                        <button
                          class="btn btn-sm btn-outline-danger ms-1"
                          :disabled="actionLoading"
                          @click="removeCompany(company)"
                        >
                          Remove
                        </button>
                      </td>
                    </tr>

                    <tr v-if="!dashboard.pending_companies.length">
                      <td colspan="4" class="text-center text-secondary py-4">
                        No pending company approvals.
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          <div class="col-lg-6">
            <div class="card border-0 shadow-sm h-100">
              <div class="card-header bg-white py-3">
                <h2 class="h5 mb-0">Open job postings</h2>
                <small class="text-secondary">
                  Current placement drives available for students.
                </small>
              </div>

              <div class="table-responsive">
                <table class="table align-middle mb-0">
                  <thead class="table-light">
                    <tr>
                      <th class="ps-3">Drive</th>
                      <th>Company</th>
                      <th>Deadline</th>
                      <th>Status</th>
                      <th class="text-end pe-3">Actions</th>
                    </tr>
                  </thead>

                  <tbody>
                    <tr
                      v-for="drive in dashboard.open_drives"
                      :key="drive.id"
                    >
                      <td class="ps-3">
                        <strong>{{ drive.job_title }}</strong>
                        <small class="d-block text-secondary">
                          {{ drive.job_type || "-" }}
                        </small>
                      </td>

                      <td>{{ drive.company_name }}</td>
                      <td>{{ formatDate(drive.application_deadline) }}</td>

                      <td>
                        <span
                          class="badge"
                          :class="badgeClass(drive.status)"
                        >
                          {{ drive.status }}
                        </span>
                      </td>

                      <td class="text-end pe-3">
                        <button
                          class="btn btn-sm btn-outline-danger"
                          :disabled="actionLoading"
                          @click="removeDrive(drive)"
                        >
                          Remove
                        </button>
                      </td>
                    </tr>

                    <tr v-if="!dashboard.open_drives.length">
                      <td colspan="5" class="text-center text-secondary py-4">
                        No open job postings.
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </section>

        <section class="card border-0 shadow-sm mb-4">
          <div class="card-header bg-white py-3">
            <div class="d-flex flex-column flex-md-row gap-3 justify-content-between align-items-md-center">
              <div><h2 class="h5 mb-0">Manage companies</h2><small class="text-secondary">Company profile and account status overview.</small></div>
              <form class="d-flex gap-2" @submit.prevent="fetchAdminDashboardData">
                <input v-model="companySearch" class="form-control form-control-sm" aria-label="Search companies" placeholder="Search company or HR">
                <button class="btn btn-sm btn-primary" type="submit">Search</button>
                <button v-if="companySearch" class="btn btn-sm btn-outline-secondary" type="button" @click="clearCompanySearch">Clear</button>
              </form>
            </div>
          </div>

          <div class="table-responsive">
            <table class="table table-hover align-middle mb-0">
              <thead class="table-light">
                <tr>
                  <th class="ps-3">Company</th>
                  <th>HR Contact</th>
                  <th>Description</th>
                  <th>Drives</th>
                  <th>Status</th>
                  <th class="text-end pe-3">Actions</th>
                </tr>
              </thead>

              <tbody>
                <tr v-for="company in dashboard.companies" :key="company.id">
                  <td class="ps-3">
                    <strong>{{ company.company_name }}</strong>
                    <small class="d-block text-secondary">
                      {{ company.website || "-" }}
                    </small>
                  </td>

                  <td>
                    {{ company.hr_name }}
                    <small class="d-block text-secondary">
                      {{ company.hr_email }}
                    </small>
                  </td>

                  <td>{{ company.description || "-" }}</td>
                  <td>{{ company.total_drives }}</td>

                  <td>
                    <span
                      class="badge"
                      :class="badgeClass(accountStatus(company))"
                    >
                      {{ accountStatus(company) }}
                    </span>
                  </td>

                  <td class="text-end pe-3">
                    <button
                      class="btn btn-sm btn-outline-secondary"
                      @click="showDetails('Company Details', company)"
                    >
                      Profile
                    </button>

                    <button
                      v-if="company.active"
                      class="btn btn-sm btn-outline-warning ms-1"
                      :disabled="actionLoading"
                      @click="deactivateCompany(company)"
                    >
                      Deactivate
                    </button>

                    <button
                      v-else
                      class="btn btn-sm btn-success ms-1"
                      :disabled="actionLoading"
                      @click="activateCompany(company)"
                    >
                      Activate
                    </button>

                    <button
                      class="btn btn-sm btn-outline-danger ms-1"
                      :disabled="actionLoading"
                      @click="blacklistCompany(company)"
                    >
                      Blacklist
                    </button>
                  </td>
                </tr>

                <tr v-if="!dashboard.companies.length">
                  <td colspan="6" class="text-center text-secondary py-4">
                    No companies found.
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <section class="card border-0 shadow-sm mb-4">
          <div class="card-header bg-white py-3">
            <div class="d-flex flex-column flex-md-row gap-3 justify-content-between align-items-md-center">
              <div><h2 class="h5 mb-0">Manage students</h2><small class="text-secondary">Student profile and account status overview.</small></div>
              <form class="d-flex gap-2" @submit.prevent="fetchAdminDashboardData">
                <input v-model="studentSearch" class="form-control form-control-sm" aria-label="Search students" placeholder="Search student, roll no.">
                <button class="btn btn-sm btn-primary" type="submit">Search</button>
                <button v-if="studentSearch" class="btn btn-sm btn-outline-secondary" type="button" @click="clearStudentSearch">Clear</button>
              </form>
            </div>
          </div>

          <div class="table-responsive">
            <table class="table table-hover align-middle mb-0">
              <thead class="table-light">
                <tr>
                  <th class="ps-3">Student</th>
                  <th>Roll Number</th>
                  <th>Branch</th>
                  <th>Contact</th>
                  <th>Applications</th>
                  <th>Status</th>
                  <th class="text-end pe-3">Actions</th>
                </tr>
              </thead>

              <tbody>
                <tr v-for="student in dashboard.students" :key="student.id">
                  <td class="ps-3">
                    <strong>{{ student.name }}</strong>
                    <small class="d-block text-secondary">
                      {{ student.email }}
                    </small>
                  </td>

                  <td>{{ student.roll_number }}</td>

                  <td>
                    {{ student.branch }}
                    <small class="d-block text-secondary">
                      Year {{ student.year_of_study }}
                    </small>
                  </td>

                  <td>{{ student.phone_number }}</td>
                  <td>{{ student.total_applications }}</td>

                  <td>
                    <span
                      class="badge"
                      :class="badgeClass(accountStatus(student))"
                    >
                      {{ accountStatus(student) }}
                    </span>
                  </td>

                  <td class="text-end pe-3">
                    <button
                      class="btn btn-sm btn-outline-secondary"
                      @click="showDetails('Student Profile', student)"
                    >
                      Profile
                    </button>

                    <button
                      class="btn btn-sm btn-outline-primary ms-1"
                      :disabled="actionLoading"
                      @click="showStudentHistory(student)"
                    >
                      History
                    </button>

                    <button
                      v-if="student.active"
                      class="btn btn-sm btn-outline-warning ms-1"
                      :disabled="actionLoading"
                      @click="deactivateStudent(student)"
                    >
                      Deactivate
                    </button>

                    <button
                      v-else
                      class="btn btn-sm btn-success ms-1"
                      :disabled="actionLoading"
                      @click="activateStudent(student)"
                    >
                      Activate
                    </button>

                    <button
                      class="btn btn-sm btn-outline-danger ms-1"
                      :disabled="actionLoading"
                      @click="blacklistStudent(student)"
                    >
                      Blacklist
                    </button>
                  </td>
                </tr>

                <tr v-if="!dashboard.students.length">
                  <td colspan="7" class="text-center text-secondary py-4">
                    No students found.
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <section class="card border-0 shadow-sm">
          <div class="card-header bg-white py-3">
            <h2 class="h5 mb-0">Job postings &amp; applications</h2>
            <small class="text-secondary">
              Current application status for all placement drives.
            </small>
          </div>

          <div class="table-responsive">
            <table class="table table-hover align-middle mb-0">
              <thead class="table-light">
                <tr>
                  <th class="ps-3">Application ID</th>
                  <th>Student</th>
                  <th>Drive</th>
                  <th>Company</th>
                  <th>Date</th>
                  <th>Stage</th>
                  <th class="text-end pe-3">Action</th>
                </tr>
              </thead>

              <tbody>
                <tr
                  v-for="application in dashboard.applications"
                  :key="application.id"
                >
                  <td class="ps-3">APP-{{ application.id }}</td>

                  <td>
                    {{ application.student_name }}
                    <small class="d-block text-secondary">
                      {{ application.roll_number }}
                    </small>
                  </td>

                  <td>{{ application.job_title }}</td>
                  <td>{{ application.company_name }}</td>
                  <td>{{ formatDate(application.application_date) }}</td>

                  <td>
                    <span
                      class="badge"
                      :class="badgeClass(application.status)"
                    >
                      {{ application.status }}
                    </span>
                  </td>

                  <td class="text-end pe-3">
                    <button
                      class="btn btn-sm btn-outline-primary"
                      @click="showDetails('Application Details', application)"
                    >
                      View
                    </button>
                  </td>
                </tr>

                <tr v-if="!dashboard.applications.length">
                  <td colspan="7" class="text-center text-secondary py-4">
                    No applications found.
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>
      </template>
    </main>

    <div
      v-if="selectedRecord"
      class="modal d-block"
      style="background-color: rgba(0, 0, 0, 0.5)"
    >
      <div class="modal-dialog modal-dialog-centered modal-dialog-scrollable">
        <div class="modal-content">
          <div class="modal-header">
            <h2 class="modal-title h5">{{ selectedRecord.title }}</h2>
            <button class="btn-close" @click="closeDetails"></button>
          </div>

          <div class="modal-body">
            <div
              v-for="[key, value] in Object.entries(selectedRecord.record)"
              :key="key"
              class="row border-bottom py-2"
            >
              <div class="col-5 text-secondary text-capitalize">
                {{ key.replaceAll("_", " ") }}
              </div>
              <div class="col-7 fw-semibold">
                {{ value ?? "-" }}
              </div>
            </div>
          </div>

          <div class="modal-footer">
            <button class="btn btn-secondary" @click="closeDetails">
              Close
            </button>
          </div>
        </div>
      </div>
    </div>

    <div v-if="selectedStudentHistory" class="modal d-block" style="background-color: rgba(0, 0, 0, 0.5)">
      <div class="modal-dialog modal-lg modal-dialog-centered modal-dialog-scrollable"><div class="modal-content">
        <div class="modal-header"><div><h2 class="modal-title h5 mb-0">Application history</h2><small class="text-secondary">{{ selectedStudentHistory.student.name }} · {{ selectedStudentHistory.student.roll_number }}</small></div><button class="btn-close" @click="selectedStudentHistory = null"></button></div>
        <div class="modal-body p-0"><div class="table-responsive"><table class="table align-middle mb-0"><thead class="table-light"><tr><th class="ps-3">Drive</th><th>Company</th><th>Applied on</th><th>Status</th><th class="pe-3">Remarks</th></tr></thead><tbody><tr v-for="application in selectedStudentHistory.applications" :key="application.id"><td class="ps-3">{{ application.job_title }}</td><td>{{ application.company_name }}</td><td>{{ formatDate(application.application_date) }}</td><td><span class="badge" :class="badgeClass(application.status)">{{ application.status }}</span></td><td class="pe-3">{{ application.remarks || '-' }}</td></tr><tr v-if="!selectedStudentHistory.applications.length"><td colspan="5" class="text-center text-secondary py-4">No application history found.</td></tr></tbody></table></div></div>
        <div class="modal-footer"><button class="btn btn-secondary" @click="selectedStudentHistory = null">Close</button></div>
      </div></div>
    </div>
  </div>
</template>
