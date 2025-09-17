import { createApp } from "vue";
import { createPinia } from "pinia";
import App from "./App.vue";
import router from "./router";
import { install as VueRecaptchaInstall } from "vue3-recaptcha-v2";

const app = createApp(App);

app.use(createPinia());
app.use(router);

// Install recaptcha
app.use(VueRecaptchaInstall, {
  sitekey: import.meta.env.VITE_RECAPTCHA_SITE_KEY,
  cnDomains: false,
});

app.mount("#app");
