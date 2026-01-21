import http from "k6/http";
import { check } from "k6";

const BASE_URL = "https://localhost:8000/api"; // Use http if local to avoid TLS overhead during stress

export const options = {
  insecureSkipTLSVerify: true,

  stages: [
    { duration: "30s", target: 50 },  // Quick ramp to your required load
    { duration: "2m", target: 300 }, // Aggressive push to find the breaking point
    { duration: "30s", target: 0 },   // Fast cool down
  ],

  thresholds: {
    // This will stop the test automatically if p(99) > 5s
    http_req_duration: [{
        threshold: "p(99)<5000", 
        abortOnFail: true, 
        delayAbortEval: "5s" 
    }],
    http_req_failed: ["rate<0.05"],
  },
};

export default function () {
  const r = Math.random();
  let res;

  if (r < 0.3) {
    res = http.get(`${BASE_URL}/books/load_featured_books`);
    http.get(`${BASE_URL}/books/facets/`);
  } else if (r < 0.5) {
    const page = Math.floor(Math.random() * 10) + 1;
    res = http.get(`${BASE_URL}/books/?page=${page}`);
  } else if (r < 0.7) {
    const categories = ["Adventure", "Fantasy", "Fiction", "Science", "Thriller"];
    const category = categories[Math.floor(Math.random() * categories.length)];
    res = http.get(`${BASE_URL}/books/?category=${category}`);
    http.get(`${BASE_URL}/books/facets/?category=${category}`);
  } else if (r < 0.9) {
    const book_id = Math.floor(Math.random() * 110) + 1;
    res = http.get(`${BASE_URL}/books/${book_id}`);
    http.get(`${BASE_URL}/books/${book_id}/reviews`);
  } else {
    const terms = ["history", "science", "art"];
    const term = terms[Math.floor(Math.random() * terms.length)];
    res = http.get(`${BASE_URL}/books/?search=${term}&ordering=relevance`);
  }
  
  // No sleep(1) here - hammer the server!
}