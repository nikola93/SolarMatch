import { createApp } from 'vue'
import './style.css'
import App from './App.vue'
import { initApi } from './api'

await initApi()

createApp(App).mount('#app')
