<script setup>
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "../stores/auth";

const router = useRouter(); const auth = useAuthStore(); const API = "http://localhost:5000/api/student";
const loading = ref(true), saving = ref(false), error = ref(""), message = ref(""), view = ref("overview"), query = ref(""), eligibleOnly = ref(true), selectedDrive = ref(null), resumeFile = ref(null);
const dashboard = ref({ profile_complete: false, student: null, summary: {}, drives: [], applications: [] });
const exportJob = ref(null);
const profile = ref({ first_name: "", last_name: "", roll_number: "", branch: "", year_of_study: new Date().getFullYear() + 1, cgpa: "", phone_number: "", skills: "", address: "", dob: "" });
const title = computed(() => ({ overview: "Student dashboard", profile: "Your profile", drives: "Placement drives", history: "Application history" }[view.value]));
function headers() { return { "Authentication-Token": auth.getAuthToken() }; }
function jsonHeaders() { return { ...headers(), "Content-Type": "application/json" }; }
function dateText(value) { return value ? new Intl.DateTimeFormat("en-IN", { day: "2-digit", month: "short", year: "numeric" }).format(new Date(`${value}T00:00:00`)) : "—"; }
function badge(status) { return { Applied: "muted", Shortlisted: "primary", Selected: "success", Rejected: "danger", Open: "success" }[status] || "muted"; }
function fillProfile(student) { if (student) Object.keys(profile.value).forEach((key) => { profile.value[key] = student[key] ?? ""; }); }
function logout() { auth.ClearAuthData(); router.push("/"); }
async function fetchData() { loading.value = true; error.value = ""; try { const params = new URLSearchParams({ eligible_only: eligibleOnly.value, search: query.value }); const response = await fetch(`${API}/dashboard?${params}`, { headers: headers() }); const data = await response.json(); if (!response.ok) throw new Error(data.message || "Could not load the dashboard."); dashboard.value = data; fillProfile(data.student); } catch (e) { error.value = e.message; } finally { loading.value = false; } }
async function saveProfile() { saving.value = true; error.value = ""; try { const response = await fetch(`${API}/profile`, { method: "PUT", headers: jsonHeaders(), body: JSON.stringify(profile.value) }); const data = await response.json(); if (!response.ok) throw new Error(data.message); message.value = data.message; view.value = "overview"; await fetchData(); } catch (e) { error.value = e.message; } finally { saving.value = false; } }
async function uploadResume() { if (!resumeFile.value) return; saving.value = true; error.value = ""; try { const form = new FormData(); form.append("resume", resumeFile.value); const response = await fetch(`${API}/resume`, { method: "POST", headers: headers(), body: form }); const data = await response.json(); if (!response.ok) throw new Error(data.message); message.value = data.message; await fetchData(); } catch (e) { error.value = e.message; } finally { saving.value = false; } }
async function applyToDrive(drive) { saving.value = true; error.value = ""; try { const response = await fetch(`${API}/drives/${drive.id}/apply`, { method: "POST", headers: headers() }); const data = await response.json(); if (!response.ok) throw new Error(data.message); message.value = data.message; selectedDrive.value = null; await fetchData(); } catch (e) { error.value = e.message; } finally { saving.value = false; } }
async function exportHistory() { saving.value = true; error.value = ""; try { const response = await fetch(`${API}/exports`, { method: "POST", headers: headers() }); const data = await response.json(); if (!response.ok) throw new Error(data.message); exportJob.value = data; message.value = data.message; } catch (e) { error.value = e.message; } finally { saving.value = false; } }
onMounted(() => { if (auth.getUserRole() !== "student") router.push("/"); else fetchData(); });
</script>

<template>
    <div class="student-shell min-vh-100">
        <nav class="navbar bg-white border-bottom sticky-top">
            <div class="container"><a class="navbar-brand fw-bold text-primary" href="#"><img src="/graduate-hat.png"
                        alt="TalentNest logo" style="width:2rem;height:2rem;object-fit:contain"> TalentNest <small
                        class="text-secondary fw-normal">Student</small></a>
                <div class="d-flex align-items-center gap-3"><span class="d-none d-md-block small text-secondary">{{
                    dashboard.student?.name || auth.getUsername() }}</span><button
                        class="btn btn-sm btn-outline-secondary" @click="logout">Log out</button></div>
            </div>
        </nav>
        <div class="container py-4 py-lg-5">
            <div class="row g-4">
                <aside class="col-lg-3">
                    <div class="side-card p-3">
                        <p class="text-uppercase small fw-bold text-secondary px-2 mb-2">Placement portal</p><button
                            v-for="item in [{ id: 'overview', label: 'Overview' }, { id: 'drives', label: 'Placement drives' }, { id: 'history', label: 'Application history' }, { id: 'profile', label: 'Edit profile' }]"
                            :key="item.id" class="nav-link w-100 text-start mb-1" :class="{ active: view === item.id }"
                            @click="view = item.id">{{ item.label }}</button>
                    </div>
                </aside>
                <main class="col-lg-9">
                    <div class="mb-4">
                        <h1 class="h2 fw-bold mb-1">{{ title }}</h1>
                        <p class="text-secondary mb-0">Discover opportunities and manage your placement journey.</p>
                    </div>
                    <div v-if="error" class="alert alert-danger">{{ error }}</div>
                    <div v-if="message" class="alert alert-success">{{ message }} <button class="btn-close float-end"
                            @click="message = ''" /></div>
                    <div v-if="loading" class="text-center py-5">
                        <div class="spinner-border text-primary"></div>
                    </div><template v-else>
                        <section v-if="view === 'overview'">
                            <div v-if="!dashboard.profile_complete" class="empty-state">
                                <h2 class="h4 fw-bold">Complete your student profile</h2>
                                <p class="text-secondary">Add your academic details and resume before applying to
                                    placement drives.</p><button class="btn btn-primary"
                                    @click="view = 'profile'">Complete profile</button>
                            </div><template v-else>
                                <div class="row g-3 mb-4">
                                    <div v-for="stat in [{ label: 'Eligible opportunities', value: dashboard.summary.open_drives }, { label: 'Applications', value: dashboard.summary.applications }, { label: 'Selected', value: dashboard.summary.selected }]"
                                        :key="stat.label" class="col-4">
                                        <div class="stat-card"><span>{{ stat.label }}</span><strong>{{ stat.value || 0
                                                }}</strong></div>
                                    </div>
                                </div>
                                <div class="card border-0 shadow-sm">
                                    <div
                                        class="card-header bg-white py-3 d-flex justify-content-between align-items-center">
                                        <div>
                                            <h2 class="h5 mb-1">Recommended drives</h2><small
                                                class="text-secondary">Open opportunities that match your
                                                profile.</small>
                                        </div><button class="btn btn-sm btn-outline-primary" @click="view = 'drives'">View
                                            all</button>
                                    </div>
                                    <div class="list-group list-group-flush">
                                        <div v-for="drive in dashboard.drives.slice(0, 3)" :key="drive.id"
                                            class="list-group-item p-3 d-flex justify-content-between align-items-center">
                                            <div><strong>{{ drive.job_title }}</strong><span
                                                    class="text-secondary ms-2">{{ drive.company_name }}</span><small
                                                    class="d-block text-secondary">Deadline {{
                                                    dateText(drive.application_deadline) }} · {{ drive.location ||
                                                    'Location TBA' }}</small></div><button
                                                class="btn btn-sm btn-primary" :disabled="drive.has_applied"
                                                @click="selectedDrive = drive">{{ drive.has_applied ? 'Applied' : 'View drive' }}</button>
                                        </div>
                                        <div v-if="!dashboard.drives.length" class="p-4 text-center text-secondary">No
                                            matching open drives right now.</div>
                                    </div>
                                </div>
                            </template>
                        </section>
                        <section v-else-if="view === 'drives'">
                            <div v-if="!dashboard.profile_complete" class="empty-state">
                                <h2 class="h4">Complete your profile first</h2><button class="btn btn-primary mt-2"
                                    @click="view = 'profile'">Go
                                    to profile</button>
                            </div><template v-else>
                                <div class="card border-0 shadow-sm mb-3">
                                    <div class="card-body">
                                        <div class="row g-2 align-items-center">
                                            <div class="col-md"><input v-model="query" class="form-control"
                                                    placeholder="Search by role, company, location"
                                                    @keyup.enter="fetchData"></div>
                                            <div class="col-md-auto">
                                                <div class="form-check"><input id="eligible-only" v-model="eligibleOnly"
                                                        class="form-check-input" type="checkbox"
                                                        @change="fetchData"><label for="eligible-only"
                                                        class="form-check-label">Eligible only</label></div>
                                            </div>
                                            <div class="col-md-auto"><button class="btn btn-primary w-100"
                                                    @click="fetchData">Search</button></div>
                                        </div>
                                    </div>
                                </div>
                                <div class="row g-3">
                                    <div v-for="drive in dashboard.drives" :key="drive.id" class="col-md-6">
                                        <article class="drive-card h-100">
                                            <div class="d-flex justify-content-between gap-2">
                                                <div>
                                                    <h2 class="h5 fw-bold mb-1">{{ drive.job_title }}</h2>
                                                    <p class="text-primary fw-semibold mb-2">{{ drive.company_name }}
                                                    </p>
                                                </div><span class="badge"
                                                    :class="`badge-${drive.is_eligible ? 'success' : 'danger'}`">{{
                                                    drive.is_eligible ? 'Eligible' : 'Not eligible' }}</span>
                                            </div>
                                            <p class="small text-secondary mb-3">{{ drive.job_description || 'No description provided.' }}</p>
                                            <div class="small mb-3">
                                                <div><strong>Package:</strong> {{ drive.salary_package || 'Not specified' }}</div>
                                                <div><strong>Location:</strong> {{ drive.location || 'Not specified' }}
                                                </div>
                                                <div><strong>Deadline:</strong> {{ dateText(drive.application_deadline)
                                                    }}</div>
                                            </div><button class="btn btn-outline-primary w-100"
                                                @click="selectedDrive = drive">View details</button>
                                        </article>
                                    </div>
                                    <div v-if="!dashboard.drives.length" class="col-12 text-center text-secondary py-5">
                                        No placement drives match your filters.</div>
                                </div>
                            </template>
                        </section>
                        <section v-else-if="view === 'history'" class="card border-0 shadow-sm">
                            <div class="card-header bg-white py-3 d-flex justify-content-between align-items-center">
                                <div>
                                    <h2 class="h5 mb-1">Your applications</h2><small class="text-secondary">Application
                                        status and placement
                                        history.</small>
                                </div><button class="btn btn-sm btn-outline-primary" :disabled="saving"
                                    @click="exportHistory">{{ saving ?
                                    'Queueing…' : 'Export CSV' }}</button>
                            </div>
                            <div v-if="exportJob" class="alert alert-info m-3 mb-0">Export queued. A download link will
                                be sent to your email.
                            </div>
                            <div class="table-responsive">
                                <table class="table align-middle mb-0">
                                    <thead>
                                        <tr>
                                            <th>Drive</th>
                                            <th>Company</th>
                                            <th>Applied on</th>
                                            <th>Status</th>
                                            <th>Remarks</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        <tr v-for="application in dashboard.applications" :key="application.id">
                                            <td><strong>{{ application.job_title }}</strong></td>
                                            <td>{{ application.company_name }}</td>
                                            <td>{{ dateText(application.application_date) }}</td>
                                            <td><span class="badge" :class="`badge-${badge(application.status)}`">{{
                                                    application.status
                                                    }}</span></td>
                                            <td>{{ application.remarks || '—' }}</td>
                                        </tr>
                                        <tr v-if="!dashboard.applications.length">
                                            <td colspan="5" class="text-center text-secondary py-4">You have not applied
                                                to any drives yet.</td>
                                        </tr>
                                    </tbody>
                                </table>
                            </div>
                        </section>
                        <section v-else class="card border-0 shadow-sm">
                            <div class="card-body p-4 p-lg-5">
                                <h2 class="h4 fw-bold">Academic and contact details</h2>
                                <p class="text-secondary">Keep your profile current so eligibility is calculated
                                    accurately.</p>
                                <form @submit.prevent="saveProfile">
                                    <div class="row g-3">
                                        <div class="col-md-6"><label class="form-label">First name *</label><input
                                                v-model="profile.first_name" class="form-control" required></div>
                                        <div class="col-md-6"><label class="form-label">Last name *</label><input
                                                v-model="profile.last_name" class="form-control" required></div>
                                        <div class="col-md-6"><label class="form-label">Roll number *</label><input
                                                v-model="profile.roll_number" class="form-control" required></div>
                                        <div class="col-md-6"><label class="form-label">Branch *</label><input
                                                v-model="profile.branch" class="form-control"
                                                placeholder="Computer Science" required></div>
                                        <div class="col-md-4"><label class="form-label">Graduating year *</label><input
                                                v-model.number="profile.year_of_study" type="number"
                                                class="form-control" required></div>
                                        <div class="col-md-4"><label class="form-label">CGPA *</label><input
                                                v-model.number="profile.cgpa" type="number" step="0.01" min="0" max="10"
                                                class="form-control" required></div>
                                        <div class="col-md-4"><label class="form-label">Phone *</label><input
                                                v-model="profile.phone_number" class="form-control" required></div>
                                        <div class="col-md-6"><label class="form-label">Date of birth</label><input
                                                v-model="profile.dob" type="date" class="form-control"></div>
                                        <div class="col-md-6"><label class="form-label">Skills</label><input
                                                v-model="profile.skills" class="form-control"
                                                placeholder="Python, Java, SQL"></div>
                                        <div class="col-12"><label class="form-label">Address</label><input
                                                v-model="profile.address" class="form-control"></div>
                                    </div><button class="btn btn-primary mt-4" :disabled="saving">{{ saving ?
                                        'Saving...' : 'Save profile'
                                        }}</button>
                                </form>
                                <hr class="my-4">
                                <h3 class="h5 fw-bold">Resume</h3>
                                <p class="small text-secondary">Upload a PDF, DOC, or DOCX resume.</p>
                                <div class="d-flex gap-2 flex-wrap"><input class="form-control" style="max-width: 380px"
                                        type="file" accept=".pdf,.doc,.docx"
                                        @change="resumeFile = $event.target.files[0]"><button
                                        class="btn btn-outline-primary" :disabled="!resumeFile || saving"
                                        @click="uploadResume">Upload
                                        resume</button><a v-if="dashboard.student?.resume_link" class="btn btn-link"
                                        :href="`http://localhost:5000${dashboard.student.resume_link}`"
                                        target="_blank">View current resume</a>
                                </div>
                            </div>
                        </section>
                    </template>
                </main>
            </div>
        </div>
        <div v-if="selectedDrive" class="modal d-block modal-backdrop-custom">
            <div class="modal-dialog modal-dialog-centered">
                <div class="modal-content">
                    <div class="modal-header">
                        <h2 class="modal-title h5">{{ selectedDrive.job_title }}</h2><button class="btn-close"
                            @click="selectedDrive = null" />
                    </div>
                    <div class="modal-body">
                        <p class="text-primary fw-semibold">{{ selectedDrive.company_name }}</p>
                        <p>{{ selectedDrive.job_description || 'No job description provided.' }}</p>
                        <dl class="row small">
                            <dt class="col-5">Package</dt>
                            <dd class="col-7">{{ selectedDrive.salary_package || 'Not specified' }}</dd>
                            <dt class="col-5">Location</dt>
                            <dd class="col-7">{{ selectedDrive.location || 'Not specified' }}</dd>
                            <dt class="col-5">Deadline</dt>
                            <dd class="col-7">{{ dateText(selectedDrive.application_deadline) }}</dd>
                            <dt class="col-5">Eligibility</dt>
                            <dd class="col-7">CGPA {{ selectedDrive.eligibility?.min_cgpa }}+, graduating {{
                                selectedDrive.eligibility?.graduating_year }}</dd>
                        </dl>
                        <div v-if="!selectedDrive.is_eligible" class="alert alert-warning small mb-0">{{
                            selectedDrive.eligibility_reasons.join('. ') }}</div>
                    </div>
                    <div class="modal-footer"><button class="btn btn-outline-secondary"
                            @click="selectedDrive = null">Close</button><button class="btn btn-primary"
                            :disabled="!selectedDrive.is_eligible || selectedDrive.has_applied || saving"
                            @click="applyToDrive(selectedDrive)">{{ selectedDrive.has_applied ? 'Already applied' :
                            'Apply now'
                            }}</button></div>
                </div>
            </div>
        </div>
    </div>
</template>

<style scoped>
.student-shell {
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
    color: #fff;
    font-size: .72rem;
}

.side-card,
.stat-card,
.drive-card,
.empty-state {
    background: #fff;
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
}

.stat-card span {
    display: block;
    font-size: .8rem;
    color: #6b7280;
}

.stat-card strong {
    font-size: 1.8rem;
}

.drive-card {
    padding: 1.25rem;
}

.empty-state {
    text-align: center;
    padding: 3.5rem 1.5rem;
}

.badge-success {
    background: #d1fae5;
    color: #047857;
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

.modal-backdrop-custom {
    background: rgba(15, 23, 42, .55);
}
</style>
