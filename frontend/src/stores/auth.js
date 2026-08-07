import { ref, computed } from 'vue'
import { defineStore } from 'pinia'

export const useAuthStore = defineStore('auth', () => {
  
  const auth_token = ref(localStorage.getItem('token') || null)
  const storedUser = localStorage.getItem('user')
  const user = ref(storedUser ? JSON.parse(storedUser) : null)
  const isAuthenticated = computed(() => !!auth_token.value)
  
  function setUserCred(token,userData) {
    auth_token.value = token
    user.value = userData
    localStorage.setItem('token', token)
    localStorage.setItem('user', JSON.stringify(userData))
    

  }
  function ClearAuthData() {
    auth_token.value = null
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    
  }
  function getAuthToken() {
    return auth_token.value
  }
  function getUserEmail(){
    return user.value ? user.value.email : null
  }
  function getUserRole(){
    return user.value ? user.value.role : null
  }
  function getUsername(){
    return user.value ? user.value.username : null
  }

  return { isAuthenticated, setUserCred, ClearAuthData, getAuthToken, getUserEmail, getUserRole, getUsername,user }
})
