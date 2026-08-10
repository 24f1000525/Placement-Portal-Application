<script setup>
import { ref } from 'vue';
import { useRouter, useRoute ,RouterLink,RouterView} from 'vue-router';

const router = useRouter();
const route = useRoute();
const userType = route.params.userType;

const username = ref('');
const email = ref(''); 
const password = ref('');
const roles = ref(userType.toLowerCase());
const passwordError = ref('');
const checkEmailResponse = ref('');
const checkUsernameResponse = ref('');

const validatePassword=()=>{
  if(password.value.length<6){
    passwordError.value="Password must be at least 6 characters long.";
    return false;
  }else{
    passwordError.value="";
    return true;
  }
};

function validateEmail() {
  // Email validation logic here
  
    fetch("http://localhost:5000/api/check_email", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ email: email.value })
    })
    .then(response => {
        if(response.ok) {
            return response.json();
        } else {
            console.log("Network response was not ok");
        }
    })
    .then(data => {
      if(data.available) {
        checkEmailResponse.value = "Email is available.";
        return true;
        
      } else {
        checkEmailResponse.value = "Email is already taken.";
        return false;
        
      }
    });
  }

  function validateUsername() {
  // Username validation logic here
  
    fetch("http://localhost:5000/api/check_username", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ username: username.value })
    })
    .then(response => {
        if(response.ok) {
            return response.json();
        } else {
            console.log("Network response was not ok");
        }
    })
    .then(data => {
      if(data.available) {
        checkUsernameResponse.value = "Username is available.";
        return true;
        
      } else {
        checkUsernameResponse.value = "Username is already taken.";
        return false;
        
      }
    });
  }

 async function Register() {
 
  if(email.value === '' || password.value === '') {
    alert("Please fill in both email and password fields.");
    return;
  }
  if(checkEmailResponse.value === "Email is already taken.") {
    alert("The email address is already registered. Please use a different email.");
    return;
  }
  
  const response= await fetch("http://localhost:5000/api/register", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      email: email.value,
      password: password.value,
      username: username.value,
      roles: roles.value
    })
  });
  if(!response.ok){
    const errorData = await response.json();
    console.log(errorData);
    alert("Registration failed: " + errorData.message);
    return;
    }
    else{
      
      const data = await response.json();
      alert(data.message);
      router.push('/login/' + userType);
      return;
    }
  }



</script>

<template>
<div class="hero-gradient min-vh-100 d-flex flex-column">
  <nav class="navbar bg-white border-bottom">
      <div class="container py-1">
        <RouterLink to="/" class="navbar-brand fw-bold text-primary"><img class="me-2" src="/graduate-hat.png" alt="TalentNest logo" style="width:2rem;height:2rem;object-fit:contain">TalentNest</RouterLink>
        <RouterLink to="/" class="btn btn-sm btn-outline-primary ms-auto">← Back to home</RouterLink>
      </div>
    </nav>
    <main class="container flex-grow-1 d-flex align-items-center justify-content-center py-5">
      <div class="card border-0 shadow-sm rounded-4 w-100" style="max-width: 450px;">
        <div class="card-body p-4 p-md-5">
          <div class="text-center mb-4"><h1 class="h2 fw-bold mb-2">Create Account</h1><p class="text-secondary small mb-0">Join TalentNest and start your placement journey.</p></div>
          <form v-on:submit.prevent="Register" class="mt-4">
             <div class="mb-3">
                <label for="Username" class="form-label small fw-semibold">Username</label>
                <input id="Username" v-model="username" type="text" class="form-control form-control-lg" placeholder="Enter your username" required @blur="validateUsername"></div>
                <div class="text-success" v-if="checkUsernameResponse && checkUsernameResponse.includes('available')">{{ checkUsernameResponse }}</div>
                <div class="text-danger" v-else-if="checkUsernameResponse">{{ checkUsernameResponse }}</div>
            <div class="mb-3">
                <label for="Email" class="form-label small fw-semibold">Email</label>
                <input id="Email" v-model="email" type="email" class="form-control form-control-lg" placeholder="name@example.com" required @blur="validateEmail"></div>
                <div class="text-success" v-if="checkEmailResponse && checkEmailResponse.includes('available')">{{ checkEmailResponse }}</div>
                <div class="text-danger" v-else-if="checkEmailResponse">{{ checkEmailResponse }}</div>
            <div class="mb-4">
                <label for="Password" class="form-label small fw-semibold">Password</label>
                <input id="Password" v-model="password" type="password" class="form-control form-control-lg" placeholder="Enter your password" required @input="validatePassword">
                <div v-if="passwordError" class="text-danger small mt-1">{{ passwordError }}</div>
            </div>
            <button class="btn btn-primary btn-lg w-100" type="submit">Create Account</button>
          </form>
          <p class="text-center text-secondary small mt-4 mb-0" >Already have an account? <RouterLink to="/login/:userType" class="text-decoration-none fw-semibold">{{ userType }} Login</RouterLink></p>
        </div>
      </div>
    </main>
    <RouterView/>
</div>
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

</style>
