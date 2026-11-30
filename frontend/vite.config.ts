import { defineConfig} from 'vite'
import vue from '@vitejs/plugin-vue'
import fs from "fs"

// https://vite.dev/config/
export default defineConfig(({ command }) => ({
  plugins: [vue()],
  server: {
    https: command === 'serve' ? {
      key: fs.readFileSync("./certs/key.pem"),
      cert: fs.readFileSync("./certs/cert.pem"),
    } : undefined,
    host: 'localhost',  // run dev server on localhost
    port: 5173,         // optional, you can change if needed
  },
}))
