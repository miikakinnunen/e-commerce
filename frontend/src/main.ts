import { createApp } from "vue";
import { createPinia } from "pinia";
import App from "./App.vue";
import router from "./router";
import vue3GoogleLogin from "vue3-google-login";
import { install as VueRecaptchaInstall } from "vue3-recaptcha-v2";


const app = createApp(App);

app.use(createPinia());
app.use(router);

const test = import.meta.env.VITE_GOOGLE_CLIENT_ID
console.log(test, "asdfadfasdf")
// 👇 Get the client ID from the environment variable
app.use(vue3GoogleLogin, {
  clientId: import.meta.env.VITE_GOOGLE_CLIENT_ID,
});

// Install recaptcha
app.use(VueRecaptchaInstall, {
  sitekey: import.meta.env.VITE_RECAPTCHA_SITE_KEY,
  cnDomains: false,
});

console.log(import.meta.env.VITE_RECAPTCHA_SITE_KEY)

app.mount("#app");
