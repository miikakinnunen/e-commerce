import { defineConfig} from 'vite'
import vue from '@vitejs/plugin-vue'
import fs from "fs"

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  server: {
    https: {
      key: fs.readFileSync("../backend/certs/key.pem"),
      cert: fs.readFileSync("../backend/certs/cert.pem"),
    },
    host: 'localhost',  // run dev server on localhost
    port: 5173,         // optional, you can change if needed
  },
})
