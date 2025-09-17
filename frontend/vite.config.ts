import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  server: {
    host: 'localhost',  // run dev server on localhost
    port: 5173,         // optional, you can change if needed
  },
})
