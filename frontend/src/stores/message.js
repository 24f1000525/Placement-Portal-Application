import { ref } from 'vue'
import { defineStore } from 'pinia'

export const useMessageStore = defineStore('message', () => {
  const messages = ref("")
  function addMessage(message) {
    messages.value=message
    setTimeout(() => {
      messages.value = ""
    }, 3000)
  }

  return { messages, addMessage }
})