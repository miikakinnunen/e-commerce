import './assets/main.css'
import { createApp } from "vue";
import { createPinia } from "pinia";
import App from "./App.vue";
import router from "./router";
import vue3GoogleLogin from "vue3-google-login";
import { install as VueRecaptchaInstall } from "vue3-recaptcha-v2";
import { createHead } from '@vueuse/head'


const app = createApp(App);
const head = createHead();

app.use(createPinia());
app.use(router);
app.use(head)



// 👇 Get the client ID from the environment variable
app.use(vue3GoogleLogin, {
  clientId: import.meta.env.VITE_GOOGLE_CLIENT_ID,
});

// Install recaptcha
app.use(VueRecaptchaInstall, {
  sitekey: import.meta.env.VITE_RECAPTCHA_SITE_KEY,
  cnDomains: false,
});


app.mount("#app");
