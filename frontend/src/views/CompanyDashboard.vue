<script setup>
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "../stores/auth";

const router = useRouter();
const auth = useAuthStore();
const baseUrl = "http://localhost:5000/api/company";
const loading = ref(true);
const saving = ref(false);
const message = ref("");
const error = ref("");
const activeView = ref("overview");
const selectedApplication = ref(null);
const editingDrive = ref(null);
const dashboard = ref({ profile_complete: false, company: null, summary: {}, drives: [], applications: [] });
const profile = ref({ company_name: "", hr_name: "", hr_email: "", hr_phone: "", website: "", description: "", address: "" });
const drive = ref({ job_title: "", job_description: "", location: "", salary_package: "", job_type: "Full-time", vacancies: 1, application_deadline: "", interview_date: "", min_cgpa: 6, graduating_year: new Date().getFullYear() + 1, eligible_branches_text: "", backlog_allowed: true });
const exportJob = ref(null);

const approved = computed(() => dashboard.value.company?.approval_status === "Approved" && !dashboard.value.company?.is_blacklisted);
const pageTitle = computed(() => ({ overview: "Company dashboard", profile: "Company profile", drives: "Create placement drive", applications: "Student applications" }[activeView.value]));

function headers() { return { "Content-Type": "application/json", "Authentication-Token": auth.getAuthToken() }; }
function logout() { auth.ClearAuthData(); router.push("/"); }
function setProfile(company) { if (company) Object.keys(profile.value).forEach((key) => { profile.value[key] = company[key] || ""; }); }
function statusClass(status) { return { Approved: "success", Pending: "warning", Rejected: "danger", Open: "success", Closed: "muted", Applied: "muted", Shortlisted: "primary", Selected: "success", Rejected: "danger" }[status] || "muted"; }
function formatDate(value) { return value ? new Intl.DateTimeFormat("en-IN", { day: "2-digit", month: "short", year: "numeric" }).format(new Date(`${value}T00:00:00`)) : "—"; }

async function request(url, options = {}) {
    const response = await fetch(`${baseUrl}${url}`, { headers: headers(), ...options });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.message || "Something went wrong.");
    return data;
}
async function loadDashboard() {
    loading.value = true; error.value = "";
    try { dashboard.value = await request("/dashboard"); setProfile(dashboard.value.company); }
    catch (err) { error.value = err.message; }
    finally { loading.value = false; }
}
async function saveProfile() {
    saving.value = true; error.value = ""; message.value = "";
    try { const data = await request("/profile", { method: "PUT", body: JSON.stringify(profile.value) }); dashboard.value.company = data.company; dashboard.value.profile_complete = true; message.value = data.message; activeView.value = "overview"; await loadDashboard(); }
    catch (err) { error.value = err.message; }
    finally { saving.value = false; }
}
async function createDrive() {
    saving.value = true; error.value = ""; message.value = "";
    try {
        const payload = { ...drive.value, eligible_branches: drive.value.eligible_branches_text.split(",").map((item) => item.trim()).filter(Boolean) };
        delete payload.eligible_branches_text;
        const data = await request("/drives", { method: "POST", body: JSON.stringify(payload) });
        message.value = data.message; drive.value = { job_title: "", job_description: "", location: "", salary_package: "", job_type: "Full-time", vacancies: 1, application_deadline: "", interview_date: "", min_cgpa: 6, graduating_year: new Date().getFullYear() + 1, eligible_branches_text: "", backlog_allowed: true }; activeView.value = "overview"; await loadDashboard();
    } catch (err) { error.value = err.message; } finally { saving.value = false; }
}
async function updateApplication(application, status) {
    saving.value = true; error.value = "";
    try { await request(`/applications/${application.id}`, { method: "PATCH", body: JSON.stringify({ status, remarks: application.remarks || null }) }); message.value = `Application marked as ${status}.`; selectedApplication.value = null; await loadDashboard(); }
    catch (err) { error.value = err.message; } finally { saving.value = false; }
}
async function exportHistory() { saving.value = true; error.value = ""; try { const data = await request("/exports", { method: "POST" }); exportJob.value = data; message.value = data.message; } catch (err) { error.value = err.message; } finally { saving.value = false; } }
function openDriveEditor(item) { editingDrive.value = { ...item }; }
async function updateDrive() { saving.value = true; error.value = ""; try { const data = await request(`/drives/${editingDrive.value.id}`, { method: "PATCH", body: JSON.stringify(editingDrive.value) }); message.value = data.message; editingDrive.value = null; await loadDashboard(); } catch (err) { error.value = err.message; } finally { saving.value = false; } }
async function closeDrive(item) { if (!confirm(`Close ${item.job_title}? Students will no longer be able to apply.`)) return; saving.value = true; error.value = ""; try { const data = await request(`/drives/${item.id}`, { method: "PATCH", body: JSON.stringify({ action: "close" }) }); message.value = data.message; await loadDashboard(); } catch (err) { error.value = err.message; } finally { saving.value = false; } }
async function removeDrive(item) { if (!confirm(`Remove ${item.job_title}? This closes the drive but preserves application history.`)) return; saving.value = true; error.value = ""; try { const data = await request(`/drives/${item.id}`, { method: "DELETE" }); message.value = data.message; await loadDashboard(); } catch (err) { error.value = err.message; } finally { saving.value = false; } }
onMounted(() => { if (auth.getUserRole() !== "company") { router.push("/"); return; } loadDashboard(); });
</script>

<template>
    <div class="company-shell min-vh-100">
        <nav class="navbar navbar-expand bg-white border-bottom sticky-top">
            <div class="container">
                <a class="navbar-brand fw-bold text-primary" href="#">
                    <img src="/graduate-hat.png" alt="TalentNest logo"
                        style="width:2rem;height:2rem;object-fit:contain"> TalentNest <small
                        class="text-secondary fw-normal">for Employers</small></a>
                <div class="d-flex align-items-center gap-3">
                    <span class="small text-secondary d-none d-md-block">{{ dashboard.company?.company_name || auth.getUsername() }}</span>
                    <button class="btn btn-sm btn-outline-secondary" @click="logout">Log out</button>
                </div>
            </div>
        </nav>
        <div class="container py-4 py-lg-5">
            <div class="row g-4">
                <aside class="col-lg-3">
                    <div class="side-card p-3">
                        <p class="text-uppercase small fw-bold text-secondary px-2 mb-2">Company portal</p>
                        <button
                            v-for="item in [{ id: 'overview', label: 'Overview' }, { id: 'profile', label: 'Company profile' }, { id: 'drives', label: 'Create drive' }, { id: 'applications', label: 'Applications' }]"
                            :key="item.id" class="nav-link w-100 text-start mb-1"
                            :class="{ active: activeView === item.id }" @click="activeView = item.id">{{ item.label
                            }}</button>
                    </div>
                </aside>
                <main class="col-lg-9">
                    <div class="d-flex justify-content-between align-items-start mb-4">
                        <div>
                            <h1 class="h2 fw-bold mb-1">{{ pageTitle }}</h1>
                            <p class="text-secondary mb-0">{{ activeView === 'overview' ? 'Track your recruitment activity and applicants.' : 'Manage your recruitment information in one place.' }}</p>
                        </div>
                        <button v-if="activeView === 'overview' && approved" class="btn btn-primary"
                            @click="activeView = 'drives'">+ Create drive</button>
                    </div>
                    <div v-if="error" class="alert alert-danger">{{ error }}</div>
                    <div v-if="message" class="alert alert-success alert-dismissible">{{ message }}
                        <button class="btn-close" @click="message = ''"></button>
                    </div>
                    <div v-if="loading" class="text-center py-5">
                        <div class="spinner-border text-primary"></div>
                        <p class="text-secondary mt-3">Loading company workspace...</p>
                    </div>
                    <template v-else>
                        <section v-if="activeView === 'overview'">
                            <div v-if="!dashboard.profile_complete" class="empty-state">
                                <h2 class="h4 fw-bold">Complete your company profile</h2>
                                <p class="text-secondary">Add your organization and HR contact details to submit the
                                    profile for admin approval.</p>
                                <button class="btn btn-primary" @click="activeView = 'profile'">Complete
                                    profile</button>
                            </div>
                            <template v-else>
                                <div class="alert" :class="approved ? 'alert-success' : 'alert-warning'">
                                    <strong>{{ approved ? 'Your company is approved.' : `Profile status:${dashboard.company.approval_status}` }}</strong>
                                    <span class="ms-1">{{ approved ? 'You can now publish placement drives.' : 'You can update your profile, but drive creation is available after admin approval.'
                                        }}</span>
                                </div>
                                <div class="row g-3 mb-4">
                                    <div v-for="stat in [{ label: 'Placement drives', value: dashboard.summary.total_drives }, { label: 'Open drives', value: dashboard.summary.open_drives }, { label: 'Total applicants', value: dashboard.summary.total_applications }, { label: 'Shortlisted', value: dashboard.summary.shortlisted }]"
                                        :key="stat.label" class="col-6 col-md-3">
                                        <div class="stat-card"><span>{{ stat.label }}</span>
                                            <strong>{{ stat.value || 0 }}</strong>
                                        </div>
                                    </div>
                                </div>
                                <div class="card border-0 shadow-sm">
                                    <div class="card-header bg-white py-3 d-flex justify-content-between">
                                        <div>
                                            <h2 class="h5 mb-1">Created placement drives</h2><small
                                                class="text-secondary">Applicant counts and current drive
                                                status.</small>
                                        </div>
                                    </div>
                                    <div class="table-responsive">
                                        <table class="table align-middle mb-0">
                                            <thead>
                                                <tr>
                                                    <th>Role</th>
                                                    <th>Deadline</th>
                                                    <th>Applicants</th>
                                                    <th>Status</th>
                                                    <th></th>
                                                </tr>
                                            </thead>
                                            <tbody>
                                                <tr v-for="item in dashboard.drives" :key="item.id">
                                                    <td><strong>{{ item.job_title }}</strong><small
                                                            class="d-block text-secondary">{{ item.location || 'Location not specified' }}</small></td>
                                                    <td>{{ formatDate(item.application_deadline) }}</td>
                                                    <td><span class="applicant-count">{{ item.total_applications
                                                            }}</span></td>
                                                    <td><span class="badge"
                                                            :class="`badge-${statusClass(item.status)}`">{{ item.status
                                                            }}</span></td>
                                                    <td class="text-end"><button class="btn btn-sm btn-outline-primary"
                                                            :disabled="saving"
                                                            @click="openDriveEditor(item)">Edit</button><button
                                                            v-if="item.status === 'Open'"
                                                            class="btn btn-sm btn-outline-warning ms-1"
                                                            :disabled="saving"
                                                            @click="closeDrive(item)">Close</button><button
                                                            class="btn btn-sm btn-outline-danger ms-1"
                                                            :disabled="saving"
                                                            @click="removeDrive(item)">Remove</button></td>
                                                </tr>
                                                <tr v-if="!dashboard.drives.length">
                                                    <td colspan="5" class="text-center text-secondary py-4">No placement
                                                        drives yet.</td>
                                                </tr>
                                            </tbody>
                                        </table>
                                    </div>
                                </div>
                            </template>
                        </section>
                        <section v-else-if="activeView === 'profile'" class="card border-0 shadow-sm">
                            <div class="card-body p-4 p-lg-5">
                                <h2 class="h4 fw-bold mb-1">Organization details</h2>
                                <p class="text-secondary mb-4">This information is reviewed by the placement
                                    administrator.</p>
                                <form @submit.prevent="saveProfile">
                                    <div class="row g-3">
                                        <div class="col-md-6">
                                            <label class="form-label">Company name *</label>
                                            <input v-model="profile.company_name" class="form-control" required>
                                        </div>
                                        <div class="col-md-6">
                                            <label class="form-label">Website</label>
                                            <input v-model="profile.website" type="url" class="form-control"
                                                placeholder="https://example.com">
                                        </div>
                                        <div class="col-md-6">
                                            <label class="form-label">HR contact name *</label>
                                            <input v-model="profile.hr_name" class="form-control" required>
                                        </div>
                                        <div class="col-md-6">
                                            <label class="form-label">HR email *</label>
                                            <input v-model="profile.hr_email" type="email" class="form-control"
                                                required>
                                        </div>
                                        <div class="col-md-6">
                                            <label class="form-label">HR phone *</label>
                                            <input v-model="profile.hr_phone" class="form-control" required>
                                        </div>
                                        <div class="col-md-6">
                                            <label class="form-label">Address</label>
                                            <input v-model="profile.address" class="form-control">
                                        </div>
                                        <div class="col-12">
                                            <label class="form-label">About the company</label>
                                            <textarea v-model="profile.description" class="form-control"
                                                rows="4"></textarea>
                                        </div>
                                    </div>
                                    <button class="btn btn-primary mt-4" :disabled="saving">{{ saving ? 'Saving...' :
                                        'Save company profile'
                                        }}</button>
                                </form>
                            </div>
                        </section>
                        <section v-else-if="activeView === 'drives'">
                            <div v-if="!approved" class="empty-state">
                                <h2 class="h4 fw-bold">Approval required</h2>
                                <p class="text-secondary">An administrator must approve your company profile before you
                                    can create a placement
                                    drive.</p>
                                <button class="btn btn-outline-primary" @click="activeView = 'profile'">Review
                                    profile</button>
                            </div>
                            <div v-else class="card border-0 shadow-sm">
                                <div class="card-body p-4 p-lg-5">
                                    <h2 class="h4 fw-bold mb-1">New placement drive</h2>
                                    <p class="text-secondary mb-4">Define the job and eligibility criteria for students.
                                    </p>
                                    <form @submit.prevent="createDrive">
                                        <div class="row g-3">
                                            <div class="col-md-6">
                                                <label class="form-label">Job title *</label>
                                                <input v-model="drive.job_title" class="form-control" required>
                                            </div>
                                            <div class="col-md-3">
                                                <label class="form-label">Job type</label>
                                                <select v-model="drive.job_type" class="form-select">
                                                    <option>Full-time</option>
                                                    <option>Internship</option>
                                                    <option>Part-time</option>
                                                </select>
                                            </div>
                                            <div class="col-md-3">
                                                <label class="form-label">Vacancies *</label>
                                                <input v-model.number="drive.vacancies" type="number" min="1"
                                                    class="form-control" required>
                                            </div>
                                            <div class="col-md-6">
                                                <label class="form-label">Location</label>
                                                <input v-model="drive.location" class="form-control">
                                            </div>
                                            <div class="col-md-6">
                                                <label class="form-label">Salary package</label>
                                                <input v-model="drive.salary_package" class="form-control"
                                                    placeholder="e.g. ₹8 LPA">
                                            </div>
                                            <div class="col-md-6"><label class="form-label">Application deadline
                                                    *</label>
                                                <input v-model="drive.application_deadline" type="date"
                                                    class="form-control" required>
                                            </div>
                                            <div class="col-md-6">
                                                <label class="form-label">Interview date</label>
                                                <input v-model="drive.interview_date" type="date" class="form-control">
                                            </div>
                                            <div class="col-12">
                                                <label class="form-label">Job description</label>
                                                <textarea v-model="drive.job_description" class="form-control"
                                                    rows="3"></textarea>
                                            </div>
                                            <div class="col-12">
                                                <hr>
                                                <h3 class="h6 fw-bold">Eligibility criteria</h3>
                                            </div>
                                            <div class="col-md-4">
                                                <label class="form-label">Minimum CGPA *</label>
                                                <input v-model.number="drive.min_cgpa" type="number" min="0" max="10"
                                                    step="0.1" class="form-control" required>
                                            </div>
                                            <div class="col-md-4">
                                                <label class="form-label">Graduating year *</label>
                                                <input v-model.number="drive.graduating_year" type="number"
                                                    class="form-control" required>
                                            </div>
                                            <div class="col-md-4"><label class="form-label">Eligible branches</label>
                                                <input v-model="drive.eligible_branches_text" class="form-control"
                                                    placeholder="CSE, IT, ECE">
                                            </div>
                                            <div class="col-12">
                                                <div class="form-check">
                                                    <input id="backlogs" v-model="drive.backlog_allowed"
                                                        class="form-check-input" type="checkbox">
                                                    <label class="form-check-label" for="backlogs">Allow students with
                                                        backlogs</label>
                                                </div>
                                            </div>
                                        </div>
                                        <button class="btn btn-primary mt-4" :disabled="saving">{{ saving ?'Creating...' : 'Publish placement drive' }}</button>
                                    </form>
                                </div>
                            </div>
                        </section>
                        <section v-else>
                            <div class="card border-0 shadow-sm">
                                <div
                                    class="card-header bg-white py-3 d-flex justify-content-between align-items-center">
                                    <div>
                                        <h2 class="h5 mb-1">Applications received</h2>
                                        <small class="text-secondary">Review candidates, shortlist them, or update the
                                            final selection
                                            status.</small>
                                    </div>
                                    <button class="btn btn-sm btn-outline-primary" :disabled="saving"
                                        @click="exportHistory">Export CSV</button>
                                </div>
                                <div v-if="exportJob" class="alert alert-info m-3 mb-0">Export queued. A download link
                                    will be sent to your
                                    email.</div>
                                <div class="table-responsive">
                                    <table class="table table-hover align-middle mb-0">
                                        <thead>
                                            <tr>
                                                <th>Student</th>
                                                <th>Drive</th>
                                                <th>Applied</th>
                                                <th>Status</th>
                                                <th></th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            <tr v-for="application in dashboard.applications" :key="application.id">
                                                <td><strong>{{ application.student_name }}</strong><small
                                                        class="d-block text-secondary">{{
                                                        application.roll_number }}</small>
                                                </td>
                                                <td>{{ application.job_title }}</td>
                                                <td>{{ formatDate(application.application_date) }}</td>
                                                <td><span class="badge"
                                                        :class="`badge-${statusClass(application.status)}`">{{
                                                        application.status }}</span></td>
                                                <td class="text-end">
                                                    <button class="btn btn-sm btn-outline-primary"
                                                        @click="selectedApplication = { ...application }">Review</button>
                                                </td>
                                            </tr>
                                            <tr v-if="!dashboard.applications.length">
                                                <td colspan="5" class="text-center text-secondary py-4">No applications
                                                    have been received.</td>
                                            </tr>
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        </section>
                    </template>
                </main>
            </div>
        </div>
        <div v-if="selectedApplication" class="modal d-block modal-backdrop-custom">
            <div class="modal-dialog modal-dialog-centered">
                <div class="modal-content">
                    <div class="modal-header">
                        <h2 class="modal-title h5">Applicant review</h2>
                        <button class="btn-close" @click="selectedApplication = null"></button>
                    </div>
                    <div class="modal-body">
                        <h3 class="h5 fw-bold mb-1">{{ selectedApplication.student_name }}</h3>
                        <p class="text-secondary">{{ selectedApplication.roll_number }} · Applied for {{
                            selectedApplication.job_title }}</p>
                        <dl class="row small mb-4">
                            <dt class="col-5">Skills</dt>
                            <dd class="col-7">{{ selectedApplication.skills || 'Not provided' }}</dd>
                            <dt class="col-5">Department</dt>
                            <dd class="col-7">{{ selectedApplication.department || 'Not provided' }}</dd>
                            <dt class="col-5">Year of study</dt>
                            <dd class="col-7">{{ selectedApplication.year_of_study || 'Not provided' }}</dd>
                            <dt class="col-5">CGPA</dt>
                            <dd class="col-7">{{ selectedApplication.cgpa ?? 'Not provided' }}</dd>
                            <dt class="col-5">Location</dt>
                            <dd class="col-7">{{ selectedApplication.location || 'Not provided' }}</dd>
                        </dl>
                        <label class="form-label">Remarks</label>
                        <textarea v-model="selectedApplication.remarks" class="form-control" rows="3"
                            placeholder="Optional recruiter notes"></textarea>
                    </div>
                    <div class="modal-footer">
                        <button class="btn btn-outline-danger me-auto" :disabled="saving"
                            @click="updateApplication(selectedApplication, 'Rejected')">Reject</button>
                        <button class="btn btn-outline-primary" :disabled="saving"
                            @click="updateApplication(selectedApplication, 'Shortlisted')">Shortlist</button>
                        <button class="btn btn-success" :disabled="saving"
                            @click="updateApplication(selectedApplication, 'Selected')">Mark selected</button>
                    </div>
                </div>
            </div>
        </div>
        <div v-if="editingDrive" class="modal d-block modal-backdrop-custom">
            <div class="modal-dialog modal-dialog-centered">
                <div class="modal-content">
                    <form @submit.prevent="updateDrive">
                        <div class="modal-header">
                            <h2 class="modal-title h5">Edit placement drive</h2><button class="btn-close" type="button"
                                @click="editingDrive = null"></button>
                        </div>
                        <div class="modal-body">
                            <div class="row g-3">
                                <div class="col-md-8"><label class="form-label">Job title</label><input
                                        v-model="editingDrive.job_title" class="form-control" required></div>
                                <div class="col-md-4"><label class="form-label">Vacancies</label><input
                                        v-model.number="editingDrive.vacancies" type="number" min="1"
                                        class="form-control" required></div>
                                <div class="col-md-6"><label class="form-label">Location</label><input
                                        v-model="editingDrive.location" class="form-control"></div>
                                <div class="col-md-6"><label class="form-label">Package</label><input
                                        v-model="editingDrive.salary_package" class="form-control"></div>
                                <div class="col-md-6"><label class="form-label">Application deadline</label><input
                                        v-model="editingDrive.application_deadline" type="date" class="form-control"
                                        required>
                                </div>
                                <div class="col-md-6"><label class="form-label">Interview date</label><input
                                        v-model="editingDrive.interview_date" type="date" class="form-control"></div>
                                <div class="col-12"><label class="form-label">Description</label><textarea
                                        v-model="editingDrive.job_description" class="form-control" rows="3"></textarea>
                                </div>
                            </div>
                        </div>
                        <div class="modal-footer"><button class="btn btn-outline-secondary" type="button"
                                @click="editingDrive = null">Cancel</button><button class="btn btn-primary"
                                :disabled="saving">{{ saving ? 'Saving…' : 'Save changes' }}</button></div>
                    </form>
                </div>
            </div>
        </div>
    </div>
</template>

<style scoped>
.company-shell {
    background: #f6f8fc;
    color: #1f2937;
}

.brand-mark {
    display: inline-grid;
    place-items: center;
    width: 2rem;
    height: 2rem;
    border-radius: .5rem;
    background: #0d6efd;
    color: white;
    font-size: .72rem;
}

.side-card,
.stat-card,
.empty-state {
    background: white;
    border: 1px solid #e9edf4;
    border-radius: .8rem;
}

.nav-link {
    border: 0;
    border-radius: .5rem;
    color: #536174;
    padding: .65rem .75rem;
    background: transparent;
}

.nav-link.active,
.nav-link:hover {
    background: #eaf2ff;
    color: #0d6efd;
    font-weight: 600;
}

.stat-card {
    padding: 1rem;
    min-height: 112px;
}

.stat-card span {
    display: block;
    color: #6b7280;
    font-size: .8rem;
}

.stat-card strong {
    display: block;
    font-size: 1.85rem;
    margin-top: .45rem;
}

.empty-state {
    text-align: center;
    padding: 3.5rem 1.5rem;
}

.badge-success {
    background: #d1fae5;
    color: #047857;
}

.badge-warning {
    background: #fef3c7;
    color: #92400e;
}

.badge-danger {
    background: #fee2e2;
    color: #b91c1c;
}

.badge-primary {
    background: #dbeafe;
    color: #1d4ed8;
}

.badge-muted {
    background: #e5e7eb;
    color: #4b5563;
}

.applicant-count {
    display: inline-grid;
    min-width: 2rem;
    height: 2rem;
    place-items: center;
    border-radius: 50%;
    background: #eaf2ff;
    color: #0d6efd;
    font-weight: 700;
}

.modal-backdrop-custom {
    background: rgba(15, 23, 42, .55);
}
</style>
