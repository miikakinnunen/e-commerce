# Dot-com-retail

## Table of Contents
1. [Overview](#overview)

2. [Setup Instructions](#setup-instructions)

3. [Usage Guide](#usage-guide)

4. [Student can explain...](#student-can-explain)

## **Overview**

This is the first task in the **advanced fullstack** specialization, goals of this task was to create a foundation for a e-commerce platform, this means that the task focuses primarly on the backend features like:

* Implementing an database
* Adding features to support user registration, logging in and out
* Adding authentication and authorization features like JWT's, CAPTCHA's, 2FA's and OAuth's.
* Creating a product catalog for the database which can be queried with multitude of varying search parameters.
* Adding automated tests for some of the key elements of the project.

As the first task is primarly about laying out the foundations of the backend and the actual customer facing frontend specifications seem to be coming only at the third task, the frontend that is included in this project is crude and raw, intentions are only to test the logical workings of the project and the data filtering that is being queried from the backend. So everything related to the frontend styling is very minimal at this stage of the project.

### Project ERD

![alt text](image.png)

## **Setup Instructions**

### **Database**

Now you got two options here, use djangos default `sqlite3` which is ready to go right from the start, or you can setup `PostgreSQL`, in real life usage `PostgreSQL` would be used but when it comes to development or testing the actual code, they both work the same, so if you want to go with `sqlite3` you can skip to **Backend** steps section, but if you want to setup `PostgreSQL`, follow these steps:

* `sudo apt install -y postgresql`
    * If you already have it installed, you can skip this, use `psql --version` to check it
* `sudo -u postgres psql`
    * If you cannot connect to the database, try `sudo systemctl start postgresql`
* Inside the psql:
    * `CREATE USER book_user with PASSWORD 'bookpassword123';`
    * `CREATE DATABASE book_shop OWNER book_user;`
    * `ALTER ROLE book_user SET client_encoding TO 'utf8';`
    * `ALTER ROLE book_user SET timezone TO 'UTC';`
    * `CREATE EXTENSION IF NOT EXISTS unaccent;`
    * `CREATE EXTENSION IF NOT EXISTS pg_trgm;`
    * `ALTER USER book_user CREATEDB`
        * This is required for testing automated tests
    * `\q`
* @`/backend` create a file called `.env` and add these lines into it:
```
    POSTGRES_DB=book_shop
    POSTGRES_USER=book_user
    POSTGRES_PASSWORD='bookpassword123'
    POSTGRES_HOST=localhost
    POSTGRES_PORT=5432
```
* @`/backend/config/settings.py`
    * in lines `110-115` you will find sqlite3 settings, you need to comment those out
    * in lines `119-128` you will find PostgreSQL settings, you need to uncomment these


### **Backend**

* **@`/backend`**
    * `python3 --version`
        * IF system packages missing (Linux/Debian):
            * `sudo apt update`
            * `sudo apt install python3-venv python3-dev -y`

    * **Installing dependencies**
        * `python3 -m venv venv`
        * `source venv/bin/activate`
        * `pip install -r requirements.txt`
        * `touch .env`

        * **Creating a Django secret and placing it into env's**
            * `python manage.py shell`
            * `python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'`
            * Copy the key and set it to backend `.env`
                * `SECRET_KEY=your-key-here`
            * Close the shell with `Ctrl+D`

    * **Populating the database**
        * `python manage.py migrate`
        * `python manage.py populate_books`
    


### **Frontend**

* **@`/frontend`**
    * `npm install`
    * `touch .env`


### **Env secrets and id's**

To fully test the authentication features, reviewees are required to create their own unique secrets, and placing them correctly into `.env` files to both `backend` and `frontend` roots:

**Enabling SMTP for password recovery**

**If you already have 2-step verification enabled, skip to step 5**
1. Go to your Google Account (http://myaccount.google.com)
2. In the left navigation panel, click **Security**
3. Under "Signing in to Google", click **2-Step Verification**
4. Follow the on-screen steps to set up 2-step Verification.
5. Navigate to: https://myaccount.google.com/apppasswords
    * Set any name to `App name` field and click `Create`
    * Copy the code and insert into to `backend/.env` as:
        * `EMAIL_HOST_PASSWORD='xxxx xxxx xxxx xxxx'` (wrap the password with `' '`)
        * Set your email to `EMAIL_HOST_USER=your-email-here` value.

**reCAPTCHA**

1. Go to Google reCAPTCHA admin console: https://www.google.com/recaptcha/admin/create
2. Register a new site:
    * Choose reCAPTCHA Challenge v2 

3. Enter domains:
    * `localhost` and `127.0.0.1` just to be sure
4. Accept terms → Submit.
5. Copy:
    * Site key → goes to Vue frontend `frontend/.env` --> `VITE_RECAPTCHA_SITE_KEY=your-key-here`
    * Secret key → goes to Django backend `backend/.env` --> `RECAPTCHA_SECRET_KEY=your-secret-here`

**Google OAuth**

1. Navitage to https://console.cloud.google.com/
2. Go to APIs & Services -> Credentials -> Create Credentials -> OAuth client ID
    * If this redirects you to `Google Auth Platform` page and notifies you have not created a project yet, create one
    * After creating the project you need to configure it, follow the steps and when asked to choose between `internal` and `external`, choose `external`.
    * After configuring the project, navigate again to `Create Credentials`
3. Choose `Web Application`
    * Give it any name
    * **`Authorized JavaScript origins`:**
        * http://localhost:5173 
        * http://127.0.0.1:5173
        * http://localhost
    * **`Authorized redirect URIs`**
        * http://localhost:5173
        * http://127.0.0.1:5173

4. Create
5. `Client ID` & `Client Secret` --->
    * `backend/.env` -->
        * `GOOGLE_CLIENT_ID=<your-id>`
        * `GOOGLE_CLIENT_SECRET=GOCSPX-<your-secret>` (make sure not to do double GOCSPX-)
    * `frontend/.env` -->
        * `VITE_GOOGLE_CLIENT_ID=<your-id>`

**Geoapify**

1. Navigate to https://myprojects.geoapify.com/login
2. Register if not existing account
3. Verify email
4. Create a Project
    * This creates automatically an API key, copy that and set it into:
        * `frontend/.env` --> `VITE_GEOAPIFY_KEY=<your-key>`

**Stripe**

1. Navigate to https://dashboard.stripe.com/login
2. Register if not existing account
3. Proceed with setup to the point when you can access `Sandbox` mode
4. In `Sandbox`, at the bottom of the screen you can `developers` menu, at the bottom of the overview tab you can find `Publishable key` and `Secret key`.
    * `backend/.evn` --->
        * `STRIPE_SECRET_KEY=<your-pk-test-key>`
        * `STRIPE_PUBLIC_KEY=<your-sk-test-key>`
        * Also create `STRIPE_WEBHOOK_SECRET=`, we will populate this later.
    * `frontend/.env` --->
        * `VITE_STRIPE_PUBLIC_KEY=<your-pk-test-key>`




## **Usage Guide**

### Navigation

Open two terminals, one at backend and one at frontend directories:

* @`/backend/`: `python manage.py runserver`
    * If your backend terminal does not have venv active, for example if you are coming back to the review after initial setup, you need to repeat `source venv/bin/activate`, when `venv` is activate you see it indicated with "`(venv)`" in front of the terminal command line.

* @`/frontend/`: `npm run dev`

* Navigate to `http://localhost:5173/
    * On the top right corner you will see the user login icon, clicking it opens up links to log in and registration pages.
        * Registration can be done with `email` and `password` with `CAPTCHA` verification
        * Logging in works with the same `email` and `password`
            * After logging in user is redirected to main page, if the user clickcs the profile icon again they can find `profile` button there, from there they can enable `2FA` for future logins, scan the QR code with your mobile device.
        * Alternatively, users can both register and login by authenticatin with Google's OAuth.
    
    * Main page filteing:
        * Open `Search Bar` on top left corner which will offer you search suggestions when you stop writing.
        * `Price range` let's you define price parameters for filtering, it will always show min max prices according to your search filters, so the lowest price shown always matches the price of a book that has the lowest prices that matches your filters.
        * `Order by` you can change the order of the list by the price or title.
        * `Categories` shows available categories and numbers represent how many books are in that category that currently match your search filters.
        * `Brands` shares the logic with categories but according to book publishers.

### Automated tests

Tests are located at `/backend/tests`, to run the automated tests:

* @`/backend`
    * `pytest`
    * `pytest --cov=.` if you want coverage



## **Student can explain...**

All the review questions that require me to explain something are gathered here, this way the actual answers are more easily grasped, and if anybody wants to visit the topic again in a later date this section should serve as a good reminder.

### Student can explain the concept of JWT and its components (header, payload, signature).
    
**JWT (JSON Web Token)** is a compact way to securely transmit information between two parties (like frontend and backend).

It’s made of three parts, separated by dots (.):

* **Header** → says what type of token it is (JWT) and which algorithm is used for signing (e.g. HS256).

* **Payload** → contains the actual data/claims, such as user ID, roles, or expiration time. This part is base64-encoded, not encrypted, so it’s visible if decoded.

* **Signature** → created by hashing the header + payload with a secret key. It’s used to verify the token wasn’t tampered with.

Example shape: `header.payload.signature`

**So the idea is**: the server signs the token, the client stores it (often in localStorage or cookies), and then sends it back with each request. The server can then check the signature to confirm it’s valid and trust the claims inside. In this project the `access token` is stored in memory and `refresh token` in a cookie.

---

### Student can explain the chosen database's scalability features and how they support potential growth of the e-commerce platform.

PostgreSQL supports potential e-commerce growth through a mix of **Vertical** (scaling up the server) and **Horizontal** (scaling out with multiple servers) strategies, while providing specialized data handling tools.

* Vertical Scalability (Performance) 📈

    * **MVCC (Multi-Version Concurrency Control)**: This allows PostgreSQL to handle a high volume of simultaneous transactions (users browsing, adding to cart) without locking tables. This means primary server can efficiently use more powerful CPUs and RAM to handle peak traffic.

* **Horizontal Scalability (Distribution)** 🌐

    * **Streaming Replication**: This is the core scaling mechanism. It allows the creation of one primary server (handling all writes, like orders/inventory) and multiple identical, read-only replicas.

        * **Benefit**: All high-traffic, repeatable operations (like product searches and catalog views) are offloaded to these replicas, protecting the write capacity of the primary server.

    * **Declarative Partitioning**: Enables large tables (like historical orders) to be split into smaller, indexed pieces (e.g., by year).

        * **Benefit**: Dramatically improves query speed by only scanning the relevant partition instead of the entire table.

* **Flexible Data Handling** ⚙️

    * **JSONB Support**: Native support for the flexible **JSONB** data type allows developers to easily store and query complex, variable data (like product variants or user preferences) without requiring rigid schema changes. This makes the platform more agile and easier to extend the data model as the business grows.
    
---

### Student can explain ACID properties and their importance in e-commerce database design.

* **A (Atomicity)**  
    * **Definition**: *All or nothing*. A transaction must either fully complete all of its operations, or none of them are performed.
    * **Importance**: Ensures that an **order is never partially processed**. If an order fails (e.g., payment fails), the inventory adjustment must also be rolled back.

* **C (Consistency)**
    * **Definition**: *Valid State*. A transaction moves the database from one valid state to another, strictly adhering to all predefined rules and constraints.
    * **Importance**: Guarantees that **inventory levels are always logical**. You can't start with 10 items and end with 11 after an order, nor can a foreign key constraint (like linking an order to a valid customer ID) be violated.

* **I (Isolation)**
    * **Definition**: *Concurrent Safety*. The results of concurrent transactions are the same as if they were executed sequentially. One transaction cannot interfere with another mid-process.
    * **Importance**: Prevents the **"double-booking" problem**. If two customers try to buy the last item at the exact same moment, Isolation ensures only one transaction succeeds, preventing the inventory from dropping below zero.

* **D (Durability)**
    * **Definition**: *Permanent Record*. Once a transaction is committed, the changes are permanent and will survive system failures, power loss, or crashes.
    * **Importance**: Confirms that once a customer sees the "Order Confirmed" screen, the **order, payment record, and inventory change are safely written to permanent storage** and will not vanish.
---

### Student can demonstrate and explain the search implementation including database design and basic text search functionality.

**Frontend manages the state (filters)** and the **Backend (Django Rest Framework with PostgreSQL)** handles efficient querying, filtering, and caching.

**Frontend Explanation (State Management)**

The user experience begins in `Home.vue`, which acts as the controller, synchronizing the entire application state with the URL:

* **URL Synchronization:**

    * The two chained `watch()` functions (watch 1 for pushing state to URL, watch 2 for reading URL to state and fetching data) form a bidirectional loop. This ensures that filter changes (like clicking a category) immediately update the URL via `router.push`, and vice-versa, making the state persistent and shareable via direct links.

* **Filter Definition:**

    * **`Facets.vue`:** Renders the available filtering options (categories, brands, price range) using data from the `/facets/` endpoint. User interaction here modifies the central `CatalogState.filters` object in the Pinia store.

    * **`SearchBar.vue`:** Manages the main text search input. It uses a **debounce timer** to wait for the user to pause typing before calling the backend's /suggest/ endpoint, efficiently providing real-time suggestions. Any searches submitted here will modify `CatalogState.filters` accordingly.

    **`Data Flow`:** Any change to `CatalogState.filters` initiates the update chain, eventually calling the backend's main `/books/` and `/facets/` endpoints with the new query parameters.

**Backend Explanation (Querying, Filtering, and Caching)**

The backend is built around the `BookViewSet` using **Django Rest Framework (DRF)**, which utilizes the **Django ORM** to perform efficient database queries.

**Database Design and Basic Text Search**

The core search functionality is handled by three Django/DRF mechanisms:

* **DjangoFilterBackend (Faceted Filtering):** The `filterset_class = BookFilter` tells DRF to use custom logic for filters like `category` or `price_min`/`price_max`. This handles the exact matching of categorical filters.

* **SearchFilter (Basic Text Search):** This is the basic, out-of-the-box text search mechanism.

    * The setting `filter_backends = [..., filters.SearchFilter]` enables this.

    * The setting `search_fields = ["title", "description", "authors__name", "brand__name", "category__name"]` is the core of the basic search. When a user sends the standard `?search=term` parameter, DRF automatically constructs a single SQL query that looks for `term` across all five specified fields using `LIKE` or `ILIKE` operators (depending on the database). This provides comprehensive text search across multiple related tables.

* **Endpoints and Caching**

The `BookViewSet` is customized with three specific endpoints:

* **`list()` (`/api/books/`)**
    * Fetches books according to the set query parameters (`filters`)
    * Uses caching for most common search requests like front page for all books and query calls that contain a single category as a search paramter, anything more complex than that is not cached and fetched from the database as this could backfire easily as caching creates a key for the specific query, so for example having a just one digit difference on price range would create two separate cache entries.

* **`facets()` (`/api/books/facets/`)**
    * Generates counts for categories, brands, and price range minimum/maximums based on the currently applied filters. These counts are displayed on the frontend to represent how many books in a category/brand fit the filter parameters.
    * It uses `qs.annotate(count=Count("id"))` after running `self.filter_queryset()` to ensure counts reflect the current search results.
    * Creates a short lived cache key for every query 

* **`suggest()` (`/api/books/suggest/`)**
    * Provides auto-completion and search suggestions for the searchbar
        * Performs simple icontains (case-insensitive search) lookups across `Book`, `Author`, and `Brand` models based on the q parameter.
        * Creates a short lived cache key for the search suggestions

All the caching logic is based much on intuitivity, in real life use the the scenarios what to cache and for how long would probably be quite different and be based on some collected data from a real usage data.

---

### Student can explain their approach to testing, integration of automated and usage of manual tests throughout the development process.

Truth be told, i approached the task in a very linear fashion, meaning that i started building features to the application from top to bottom according to the description page, this means that the automated tests very basically the very last feature i build and hence the automated tests were not really utilized during the development of other components. The components i build i was basically testing them manually as i was building them, same goes with the `CAPTCHA`, `OAuth` and `2FA`. 

As a hindsight, i would probably create the models for the database first, then create the automated tests and then start building the backend view components that are responsible for catching the API calls and doing the actual interractions with the database.

---

### Student can explain their chosen architectural approach and justify how it aligns with their platform's scalability requirements.

#### Different approaches

There are three primary architectural approaches for building a software application: **Monolith, Modular Monolith, and Microservices**. They differ mainly in how the application's components are structured, communicated, and deployed.

---

**Monolith (Traditional)**

A **Monolith** is the traditional architectural style where the entire application—frontend, backend, and database access logic—is built, packaged, and deployed as a single, indivisible unit. It's often simple and fast to start.

* **Key Characteristics**

    * **Deployment:** One massive war file, container, or executable. To update any part (e.g., fixing a bug in the inventory module), you must redeploy the entire application.

    * **Technology:** All modules (user, product, order) use the same technology stack, programming language, and share the same codebase and database connection.

    * **Communication:** Components communicate directly through in-memory function calls.

---

**Modular Monolith (Hybrid)**

In a **Modular Monolith** approach, the application is still deployed as a single unit (like a monolith) but the codebase is strictly separated into independent, internally focused modules (e.g., separate Django apps for `catalog`, `orders`, `users`).

* **Key Characteristics**

    * **Deployment:** Still a single deployment, but the internal code boundaries are rigid.

    * **Technology:** Still uses a unified technology stack.

    * **Communication:** Modules primarily communicate via in-memory function calls, but they enforce stricter interfaces, sometimes using event queues internally to prepare for future separation.

    * **Difference in Action:** If you update the Orders module, you still redeploy the whole application, but the codebase enforces separation, making the code cleaner and easier to extract later.

---

**Microservices**

**Microservices** is an architectural style where a large application is broken down into a collection of smaller, independent services. Each service runs in its own process, manages its own data, and communicates over a lightweight mechanism, typically **HTTP/REST or message queues**.

* **Key Characteristics**

    * **Deployment:** Each service is deployed **independently**. Fixing a bug in the Inventory service requires only deploying that service, with zero downtime for the Product Catalog service.

    * **Technology:** Services can use different technologies (polyglot persistence). The Search service might use **PostgreSQL with JSONB** for structured data, while the Analytics service might use a **NoSQL database**.

    **Communication:** Services communicate **over the network** (e.g., Service A sends an HTTP request to Service B).

    * **Difference in Action:** The complexity shifts from one large codebase to managing and coordinating many small, distributed services.

---

#### Scalability

The project takes an **modular monolith** architecture approach with Django REST Framework for the backend, Vue.js for the frontend, and PostgreSQL for data storage. This separation supports scalability, since backend, database, and frontend can be scaled independently. PostgreSQL adds features like indexing and replication to handle growing data and traffic efficiently.