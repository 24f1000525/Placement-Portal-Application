<script setup>
import{useRoute,RouterLink,RouterView,useRouter}from"vue-router";
import{ref}from"vue";
import {useAuthStore} from '../stores/auth.js'

const route=useRoute();
const userType=route.params.userType;
const router=useRouter();
const authStore = useAuthStore();

const email=ref("");
const password=ref("");
const passwordError=ref("");

const checkAdmin=()=>{
  if(userType.toLowerCase()==="admin"){
    return true;
  }
  else{
    return false;
  }
}

const validatePassword=()=>{
  if(password.value.length<6){
    passwordError.value="Password must be at least 6 characters long.";
    return false;
  }else{
    passwordError.value="";
    return true;
  }
};

async function login(){
    if(email.value===""||password.value===""){
        alert("Please fill in both email and password fields.");
        return;
    }

    const response=await fetch("http://127.0.0.1:5000/api/login",{
        method:"POST",
        headers:{
            "Content-Type":"application/json"
        },
        body:JSON.stringify({
            email:email.value,
            password:password.value,
            role:userType.toLowerCase()
            })
    });
    if(!response.ok){
        const errorData=await response.json();
        alert("Login failed: " + errorData.message);
        return;
    }
    else{
        const data=await response.json();
        const userData={
            email:data.email,
            role:data.roles[0],
            username:data.username
            
        }
        authStore.setUserCred(data.auth_token, userData);
        
        router.push(`/${userType}/dashboard`);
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
          <div class="text-center mb-4"><h1 class="h2 fw-bold mb-2">{{ userType }} Login</h1><p class="text-secondary small mb-0">Sign in to access your placement dashboard.</p></div>
          <form v-on:submit.prevent="login" class="mt-4">
            <div class="mb-3">
                <label for="Email" class="form-label small fw-semibold">Email</label>
                <input id="Email" v-model="email" type="email" class="form-control form-control-lg" placeholder="name@example.com" required></div>
            <div class="mb-4">
                <label for="Password" class="form-label small fw-semibold">Password</label>
                <input id="Password" v-model="password" type="password" class="form-control form-control-lg" placeholder="Enter your password" required @input="validatePassword">
                <div v-if="passwordError" class="text-danger small mt-1">{{ passwordError }}</div>
            </div>
            <button class="btn btn-primary btn-lg w-100" type="submit">{{ userType }} Login</button>
          </form>
          <p class="text-center text-secondary small mt-4 mb-0" v-if="!checkAdmin()">New {{ userType.toLowerCase() }}? <RouterLink :to="`/register/${userType}`" class="text-decoration-none fw-semibold">Create an account</RouterLink></p>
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
