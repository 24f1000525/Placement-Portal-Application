<script setup>
import { RouterLink,RouterView } from 'vue-router'

</script>

<template>
 <nav class="navbar navbar-expand-lg bg-white border-bottom sticky-top">
   <div class="container py-1">
        <a class="navbar-brand fw-bold text-primary" href="#"><img class="me-2" src="/graduate-hat.png" alt="TalentNest logo" style="width:2rem;height:2rem;object-fit:contain">TalentNest</a>
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbar"><span class="navbar-toggler-icon"></span></button>
        <div id="navbar" class="collapse navbar-collapse">
          <ul class="navbar-nav mx-auto mb-2 mb-lg-0">
            <li class="nav-item"><a class="nav-link active" href="#home">Home</a></li>
            <li class="nav-item"><a class="nav-link" href="#jobs">Jobs</a></li>
            <li class="nav-item"><a class="nav-link" href="#services">Career Path</a></li>
            <li class="nav-item"><RouterLink to="/login/Company" class="nav-link">Company</RouterLink></li>
            <li class="nav-item"><RouterLink to="/login/Admin" class="nav-link">Admin</RouterLink></li>
          </ul>
          <div class="d-flex gap-2"><RouterLink to="/login/Student" class="btn btn-light">Sign in</RouterLink><RouterLink to="/register/Student" class="btn btn-primary">Create Account</RouterLink></div>
        </div>
    </div>
</nav>
<RouterView/>

<main id="home">
      <section class="hero-gradient py-5">
        <div class="container py-lg-5">
          <div class="row align-items-center g-5">
            <div class="col-lg-7">
              <span class="badge text-bg-light text-primary border px-3 py-2 rounded-pill mb-3">PLACEMENT SEASON 2026</span>
              <h1 class="display-3 fw-bold lh-sm">Your next <span class="text-primary">opportunity</span> starts here.</h1>
              <p class="lead text-secondary mt-3 mb-4 col-lg-10">Discover internships and graduate roles, sharpen your skills, and take your first confident step into the world of work.</p>
              <div class="d-flex flex-wrap gap-3"><a href="#jobs" class="btn btn-primary btn-lg px-4">Explore opportunities</a><a href="#services" class="btn btn-outline-primary btn-lg px-4">How it works</a></div>
              <div class="d-flex flex-wrap gap-4 mt-5 text-secondary small"><span><strong class="text-dark d-block fs-4">300+</strong>Hiring companies</span><span><strong class="text-dark d-block fs-4">1,250</strong>Open roles</span><span><strong class="text-dark d-block fs-4">92%</strong>Placement success</span></div>
            </div>
            <div class="col-lg-5">
              <div class="card shadow-lg border-0 rounded-4 overflow-hidden">
                <img src="../assets/placement.jpg" alt="Landing page hero image" class="img-fluid" />
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="py-5 bg-white">
        <div class="container">
            <p class="text-center text-secondary small fw-semibold mb-4">OPPORTUNITIES FROM LEADING EMPLOYERS</p>
            <div class="row text-center text-secondary fw-bold g-3">
                <div class="col-4 col-md">NORTH<span class="text-primary">STAR</span></div>
                <div class="col-4 col-md">atelier</div>
                <div class="col-4 col-md">LUMEN</div>
                <div class="col-6 col-md">orbit.</div>
                <div class="col-6 col-md">vertex</div>
            </div>
        </div>
      </section>

      <section id="services" class="py-5 bg-light">
        <div class="container py-lg-4">
            <div class="text-center mb-5"><span class="text-primary fw-semibold small">CAREER SUPPORT, SIMPLIFIED</span>
                <h2 class="display-6 fw-bold mt-2">Everything to help you move forward.</h2><p class="text-secondary mx-auto col-lg-6">From finding the right role to preparing for your interview, our tools make every next step clearer.</p>
            </div>
            <div class="row g-4">
                <div class="col-md-4">
                    <div class="card h-100 border-0 shadow-sm">
                        <div class="card-body p-4">
                            <div class="icon-circle bg-primary-subtle text-primary mb-4">⌕</div>
                            <h3 class="h5 fw-bold">Explore roles</h3>
                            <p class="text-secondary small">Search placements and internships by company, skill, location, or stream.</p>
                            <a href="#jobs" class="text-decoration-none fw-semibold small">Browse jobs →</a>
                        </div>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="card h-100 border-0 shadow-sm">
                        <div class="card-body p-4">
                            <div class="icon-circle bg-success-subtle text-success mb-4">↗</div>
                            <h3 class="h5 fw-bold">Build your profile</h3>
                            <p class="text-secondary small">Create a profile that shows hiring teams what makes you a great fit.</p>
                            <a href="#" class="text-decoration-none fw-semibold small">Complete profile →</a>
                        </div>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="card h-100 border-0 shadow-sm">
                        <div class="card-body p-4">
                            <div class="icon-circle bg-warning-subtle text-warning-emphasis mb-4">✓</div>
                            <h3 class="h5 fw-bold">Apply for drives</h3>
                            <p class="text-secondary small">Apply to campus hiring drives, track your application status, and take the next step towards getting placed.</p>
                            <a href="#events" class="text-decoration-none fw-semibold small">View active drives →</a>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <section id="jobs" class="py-5">
        <div class="container py-lg-4">
            <div class="d-flex flex-column flex-md-row justify-content-between align-items-md-end gap-3 mb-4">
                <div><span class="text-primary fw-semibold small">FEATURED OPPORTUNITIES</span>
                    <h2 class="display-6 fw-bold mt-2 mb-0">Find a role that fits.</h2>
                </div>
                <a href="#" class="btn btn-outline-primary">See all jobs</a>
            </div>
            <div class="row g-4">
                <div class="col-md-4">
                    <div class="card h-100">
                        <div class="card-body p-4">
                            <span class="company-mark bg-danger-subtle text-danger mb-4">P</span>
                            <span class="badge bg-light text-dark border float-end">INTERNSHIP</span>
                            <h3 class="h5 fw-bold mt-4">UX Research Intern</h3>
                            <p class="text-secondary small">Prism Studio · Bengaluru</p>
                            <hr>
                            <div class="d-flex justify-content-between text-secondary small"><span>Design</span>
                                <span>8 weeks</span>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="card h-100">
                        <div class="card-body p-4">
                            <span class="company-mark bg-primary-subtle text-primary mb-4">C</span>
                            <span class="badge bg-light text-dark border float-end">FULL-TIME</span>
                            <h3 class="h5 fw-bold mt-4">Graduate Engineer</h3>
                            <p class="text-secondary small">CloudPeak · Hyderabad</p>
                            <hr>
                            <div class="d-flex justify-content-between text-secondary small"><span>Engineering</span>
                                <span>Graduate role</span>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="card h-100">
                        <div class="card-body p-4">
                            <span class="company-mark bg-success-subtle text-success mb-4">M</span>
                            <span class="badge bg-light text-dark border float-end">INTERNSHIP</span>
                            <h3 class="h5 fw-bold mt-4">Business Analyst</h3>
                            <p class="text-secondary small">Motive · Mumbai</p>
                            <hr>
                            <div class="d-flex justify-content-between text-secondary small"><span>Consulting</span>
                                <span>12 weeks</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <section id="events" class="py-5 bg-primary text-white">
        <div class="container py-lg-4 text-center">
            <span class="small fw-semibold">GET READY FOR WHAT'S NEXT</span>
            <h2 class="display-6 fw-bold mt-2">Your career journey is just getting started.</h2>
            <p class="text-white-50 col-lg-6 mx-auto">Create your profile today and receive personalised opportunities, resources, and event invitations.</p>
            <a href="#" class="btn btn-light btn-lg px-4 mt-2">Create your profile</a>
        </div>
    </section>
    </main>

    <footer class="bg-dark text-white-50 py-4">
        <div class="container d-flex flex-column flex-md-row justify-content-between small gap-2">
            <span>© 2026 TalentNest</span>
            <span>Student placement portal</span>
        </div>
    </footer>


</template>

<style scoped>
    .hero-gradient{
        background: linear-gradient(135deg, #eef5ff 0%, #f9fbff 65%, #e8f1ff 100%);
    }

    .brand-box {
        display: inline-grid;
        place-items: center;
        width: 2rem;
        height: 2rem;
        color: #fff;
        background: var(--bs-primary);
        border-radius: .45rem;
        font-size: .68rem;
    }

    .company-mark,
    .icon-circle {
        display: inline-grid;
        place-items: center;
        width: 2.5rem;
        height: 2.5rem;
        border-radius: .6rem;
        font-weight: 700;
    }

    .icon-circle {
        font-size: 1.35rem;
    }

</style>
