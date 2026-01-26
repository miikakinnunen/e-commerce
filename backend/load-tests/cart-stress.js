import http from "k6/http";
import { check, sleep } from "k6";

const BASE_URL = "https://localhost:8000/api";

export const options = {
  insecureSkipTLSVerify: true,
  stages: [
    { duration: "1m", target: 100 },
    { duration: "1m", target: 200 },
    { duration: "1m", target: 300 },
    { duration: "1m", target: 400 },
    { duration: "1m", target: 500 },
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
  const params = { headers: { "Content-Type": "application/json" } };
  const r = Math.random();
  const book_id = Math.floor(Math.random() * 100) + 1;

  http.get(`${BASE_URL}/books/${book_id}`);

  sleep(Math.random() * 2 + 2);

  const addRes = http.post(
    `${BASE_URL}/cart/add/`,
    JSON.stringify({ book_id: book_id, quantity: 1 }),
    params
  );

  const addCheck = check(addRes, {
    "Add to cart success": (r) => r.status === 201 || r.status === 200,
    "Has items in response": (r) => r.json().items && r.json().items.length > 0,
  });

  if (addCheck) {
    const items = addRes.json().items;
    const addedItem = items.find((i) => i.book.id === book_id);

    if (!addedItem) return;

    sleep(Math.random() * 2 + 2);

    if (r < 0.4) {
      // 40% add another book
      const book_id2 = Math.floor(Math.random() * 100) + 1;
      http.get(`${BASE_URL}/books/${book_id2}`);
      http.post(
        `${BASE_URL}/cart/add/`,
        JSON.stringify({ book_id: book_id2, quantity: 1 }),
        params
      );

      sleep(Math.random() * 2 + 2);

      if (r < 0.2) {
        // 20% remove the initial book
        const delRes = http.del(`${BASE_URL}/cart/item/${addedItem.id}/`);
        check(delRes, { "Item removed": (r) => r.status === 200 });
      }
    } else if (r < 0.7) {
      // 30% update quantity 
      const patchRes = http.patch(
        `${BASE_URL}/cart/item/${addedItem.id}/`,
        JSON.stringify({ quantity: 2 }),
        params
      );
      check(patchRes, { "Quantity update OK": (r) => r.status === 200 });
    }

    sleep(Math.random() * 2 + 2);

    const sugRes = http.get(`${BASE_URL}/cart/suggestions/`);
    check(sugRes, { "Suggestions received": (r) => r.status === 200 });
  }
}