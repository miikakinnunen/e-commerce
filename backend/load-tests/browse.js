import http from "k6/http";
import { check, sleep } from "k6";

const BASE_URL = "https://localhost:8000/api";

export const options = {
  insecureSkipTLSVerify: true,

  stages: [
    { duration: "1m", target: 10 },  // warm-up
    { duration: "2m", target: 30 },  // normal load
    { duration: "2m", target: 50 },  // REQUIRED load
    { duration: "2m", target: 50 },  // sustain peak
    { duration: "2m", target: 75 },  // push beyond
    { duration: "2m", target: 100 }, // find breaking point
    { duration: "1m", target: 0 },   // cool down
  ],

  thresholds: {
    // Task requirements
    http_req_duration: [
      "p(90)<2000",  // 90% < 2s
      "p(99)<5000",  // breaking point definition
    ],
    http_req_failed: [
      "rate<0.05",   // <5% errors
    ],
  },
};


export default function () {
  const r = Math.random();

  if (r < 0.3) {
    // 30% home page entry
    http.get(`${BASE_URL}/books/load_featured_books`);
    http.get(`${BASE_URL}/books/facets/`)
  } else if (r < 0.5) {
    // 20% browsing pages of all-list
    const page = Math.floor(Math.random() * 10) + 1;
    http.get(`${BASE_URL}/books/?page=${page}`);
  } else if (r < 0.7) {
    // 20% of browsing categories
    const categories = [
        "Adventure", "Arcane+Computing", "Biography", "Classic", "Dystopian", 
        "Fantasy", "Fiction", "Hard+Sci-Fi", "Historical+Fiction", "History", 
        "Horror", "Literary+Fiction", "Memoir", "Mystery", "Mythology", 
        "Nature", "Non-Fiction", "Post-Apocalyptic", "Psychological+Thriller", 
        "Psychology", "Science", "Science+Fantasy", "Science+Fiction", 
        "Speculative+Fiction", "Thriller", "Urban+Fantasy", "Young+Adult"
        ];
    const category = categories[Math.floor(Math.random() * categories.length)]
    http.get(`${BASE_URL}/books/?category=${category}`)
    http.get(`${BASE_URL}/books/facets/?category=${category}`)

  } else if (r < 0.9) {
    // 20% looking at book details¨
    const book_id = Math.floor(Math.random() * 110) + 1;
    http.get(`${BASE_URL}/books/${book_id}`)
    http.get(`${BASE_URL}/books/${book_id}/reviews`)

  } else {
    // 15% search (expensive)
    const terms = ["history", "science", "art", "war", "music"];
    const term = terms[Math.floor(Math.random() * terms.length)];
    http.get(`${BASE_URL}/books/?search=${term}&ordering=relevance`);
    http.get(`${BASE_URL}/books/facets/?search=${term}&ordering=relevance`);
  }

  sleep(1);
}
