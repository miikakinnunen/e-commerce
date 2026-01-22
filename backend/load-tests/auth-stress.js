import http from "k6/http";
import { check, sleep } from "k6";
import { randomString } from "https://jslib.k6.io/k6-utils/1.4.0/index.js";

const BASE_URL = "https://localhost:8000/api";

export const options = {
  insecureSkipTLSVerify: true,

  stages: [
    { duration: "30s", target: 5 },
    { duration: "30s", target: 50 },
    { duration: "30s", target: 75 },
    { duration: "30s", target: 125 },
    { duration: "30s", target: 175 },
    { duration: "30s", target: 200 },
    { duration: "30s", target: 250 },
    { duration: "30s", target: 300 },
    { duration: "30s", target: 350 },
    { duration: "30s", target: 400 }, // expected peak
    { duration: "30s", target: 0 },
  ],

  thresholds: {
    http_req_failed: ["rate<0.05"],
    http_req_duration: [
      { threshold: "p(99)<5000", abortOnFail: true, delayAbortEval: "5s" },
      { threshold: "p(90)<2000", abortOnFail: true, delayAbortEval: "5s" }
    ],
  },
};

export default function () {
  const email = `user_${__VU}_${randomString(6)}@test.com`;
  const password = "TestPassword123!";

  // ---- REGISTER (10%) ----

    const res = http.post(
      `${BASE_URL}/users/register/`,
      JSON.stringify({
        email: email,
        password: password,
        password2: password,
        recaptcha: "test-bypass-token",
      }),
      { headers: { "Content-Type": "application/json" } }
    );

    check(res, {
      "register success or duplicate": (r) =>
        r.status === 201 || r.status === 400,
    });

    sleep(Math.random() * 2 + 2);

    // ---- LOGIN ----
    const loginRes = http.post(
        `${BASE_URL}/users/login/`,
        JSON.stringify({ email, password }),
        { headers: { "Content-Type": "application/json" } }
    );

    check(loginRes, {
        "login success or 2FA": (r) =>
        r.status === 200 &&
        (r.json("access") !== undefined ||
        r.json("twofa_required") === true),
    });

    // ---- AUTHENTICATED CALL (only if no 2FA) ----
    const token = loginRes.json("access");
    if (token) {
        const jar = http.cookieJar();
        const cookies = jar.cookiesForURL(loginRes.url);
    

    sleep(Math.random() * 2 + 2);
    // 4. ---- LOGOUT ----
    // We send the Access Token in headers AND the cookies will be sent automatically
    // because k6 manages the Cookie Jar for the VU.
        const logoutRes = http.post(`${BASE_URL}/users/logout/`, null, {
        headers: { 
            "Authorization": `Bearer ${token}`,
            "Content-Type": "application/json" 
        },
        });

        check(logoutRes, {
        "logout status is 205": (r) => r.status === 205,
        });

    }

  sleep(1);
}
