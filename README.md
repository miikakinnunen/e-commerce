# Dot-com-retail

## Table of Contents
1. [Overview](#overview)

2. [Setup Instructions](#setup-instructions)

3. [Usage Guide](#usage-guide)

4. [Load Testing Report](#load-testing-report)

5. [Student can explain...](#student-can-explain)

## **Overview**

This is the third task in the **advanced fullstack** specialization, goals of the first task was to create a foundation for a e-commerce platform, this meant that the task focused primarly on the backend features like:

* Implementing an database
* Adding features to support user registration, logging in and out
* Adding authentication and authorization features like JWT's, CAPTCHA's, 2FA's and OAuth's.
* Creating a product catalog for the database which can be queried with multitude of varying search parameters.
* Adding automated tests for some of the key elements of the project.

Second task focused on mostly on building features like:

* Adding a shopping cart
* Creating Order and Checkout processes
* Implementing Payment system

This task's main objectives were to:

* Add user reviews & ratings system
* Add admin functionality for admin users
* Finish the frontend side of the task including making sure it adheres SEO and Accessibility requirements
* Adding automated tests
* Performing load tests and creating a report from it

### Project ERD

![alt text](ERD.png)

## **Setup Instructions**

I have included `envtemplate.txt` files in both `backend` and `frontend`, at this point rename both of them to `.env`, the fields there we will populate further down the line of this setup.

### **Database**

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

    * **Create Superuser**
        * `python manage.py createsuperuser`
            * This should prompt you with a email and password, i recommend using your own email as this makes overall testing easier, eitherway remember the email and password.
    


### **Frontend**

* **@`/frontend`**
    * `npm install`
    * `touch .env`


### **Env secrets and ID's**

To fully test the authentication features, reviewees are required to create their own unique secrets, and placing them correctly into `.env` files to both `backend` and `frontend` roots:

**Enabling SMTP for password recovery**

**If you already have 2-step verification enabled, skip to step 5**
1. Go to your Google Account (https://myaccount.google.com)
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
        * https://localhost:5173
    * **`Authorized redirect URIs`**
        * http://localhost:5173
        * http://127.0.0.1:5173
        * https://localhost:5173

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
        * `backend/.env` --> `GEOAPIFY_API_KEY=<your-key>`
        * `frontend/.env` --> `VITE_GEOAPIFY_KEY=<your-key>`

**Stripe**

1. Navigate to https://dashboard.stripe.com/login
2. Register if not existing account
3. Proceed with setup to the point when you can access `Sandbox` mode
4. In `Sandbox`, at the bottom of the screen you can `developers` menu, at the bottom of the overview tab you can find `Publishable key` and `Secret key`.
    * `backend/.evn` --->
        * `STRIPE_SECRET_KEY=<your-pk-test-key>`
        * `STRIPE_PUBLIC_KEY=<your-sk-test-key>`
    * `frontend/.env` --->
        * `VITE_STRIPE_PUBLIC_KEY=<your-pk-test-key>`
5. Stripe CLI:
    * Navigate to https://docs.stripe.com/stripe-cli/install and follow your OS instructions
        * perform `stripe login` and pairing between your account and computer




## **Usage Guide**

### Navigation

* At the root of the procjet you will find two scripts you can use to run and stop the application:
    * `./start_all.sh` to run everything related
        * Once you start the services, you should be able to receive `STRIPE_WEBHOOK_SECRET` as a response from Stripe in the terminal, it should look something like this `> Ready! You are using Stripe API Version [2025-10-29.clover]. Your webhook signing secret is whsec_e870efb10cff130d3`, copy the secret value into the `backend/.env` and restart services (`./stop_all.sh` --> `./start_all.sh`)
    * `./stop_all.sh` to stop processes

* Navigate to `https://localhost:5173/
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

    * Creating Orders:
        * Clicking books takes you to their detail page, from here you can add them into the cart, once added addition will be displayed at the top right corner at the Cart icon.
        * Clicking the Cart icon takes you to Cart Summary where you can manage quantities of the items as well as see the total calculations.
        * Fill out the form, place the order and proceed to payment.
            * Missing fields and error checking here is obvious but network errors you can simulate by opening another terminal and shutting down backend with `pkill -f "manage.py runserver"` at `backend` directory, after this you can start it again with `python manage.py runserver`.
        * Stripe provides multiple test cards to check for different response scenarios, in payment click `Card` and use following test card numbers:
            * **Successful payment:** `4242 4242 4242 4242`
            * **Card Declined:** `4000 0000 0000 0002`
            * **Insufficient Funds:** `4000 0000 0000 9995`
            * **Expired Card:** `4000 0000 0000 0069`
            * For all cards use any expiration date in the future and any random CSV number (three digits).

    * Order Management:
        * Click profile icon on the main page and from the dropdown `My Orders`
        * Here you can filter orders by the date and statuses, clicking an order opens up more details
            * As described in the extras section at the end of this readme, tracking code will be added once the order has been shipped.

    * Admin Panel:
        * Log into your superuser account and under the profile icon you should be able to find link to Admin pages, from here is pretty straightforward.


### Automated tests

Tests are located at `/backend/tests`, to run the automated tests:

* @`/backend`
    * `pytest`
    * `pytest --cov=.` if you want coverage

Most relevant tests are:
* `test_registration.py`
* `test_users.py`
* `test_adminfunctionality.py`
* `test_cart.py`
* `test_catalog.py`
* `test_order_flow.py`

`test_throttle.py` will show failed as throttling is disabled from the settings, you can enable this by changing value of `DISABLE_THROTTLING` to `False` from  `/backend/config/settings.py`, then run the throttle test with `pytest tests/test_throttle.py`



## Load Testing Report

All load testing files are located at `/backend/load-tests/`, all the tests were performed using k6. Total of six different scenarios are included, three different usage scenarios and each of them have two separate load scenarios, one that aims for more realistic load and another to stress the limits.

### Catalog browsing (`browse.js`)

A load test simulating realistic browsing behavior was done by using k6 (as following tests as well). The platform was tested with up to 100 concurrent users over a 12-minute period, which was double the amount of concurrent users that the task required, generating over 77,000 HTTP requests. The system sustained an average throughput of approximately 107 requests per second with a 0% error rate. Response times remained well below performance targets, with 90% of requests completing in under 30 ms and 99% under 50 ms clearing the task requirement easily which was set to 90% of requests within 2 seconds. No noticeable performance degradation was observed at the required load of 50 nor at 100 concurrent users, and system resource utilization did not exceed critical thresholds. The results indicate that the platform comfortably meets all defined performance objectives and has additional capacity for higher traffic volumes. At approximately 50 concurrent users, the application process reached ~90% utilization of a single CPU core. Total system CPU utilization remained well below 90%.

**Summary**

* Reponse Time
    * Requirement: 90% < 2s
    * Result: 29.31ms
* Concurrent Users
    * Requirement: 50 users
    * Result: 100+ users
* Min Throughput
    * Requirement: 10 TPS
    * Result: 107 TPS
* Success Rate
    * Requirement: 98%+
    * Result: 100%
* Expected Throughput
    * Normal load (~50 users): ~50-55 requests/sec
    * Peak sustained load (~100 users): ~107 requests/sec


### Stress Test (`browse-stress.js`)

Since we were far from error thresholds task had, i created a another test in pure purpose to find limits and bottlenecks, in this i removed the sleep timer and made the user curve more aggressive, as a result the primary bottleneck was **Web Server Worker/Socket Limit**, while the total system CPU and memory usages were far below 90% of the system usage, `i/o timeout`'s started popping up aggressively at around 250 concurrent users and 161 TPS (again task requirement target was 10 so this was exceeded easily).

### The Bottleneck: Connection and Worker Concurrency

During the stress test, request failures (dial: i/o timeout) began occurring at approximately 250 concurrent users, even though total system CPU and memory utilization remained well below 90%.

This indicates that the primary bottleneck is connection concurrency at the web server layer, not raw CPU or memory capacity. When the number of simultaneous incoming connections exceeded what the server could accept and process concurrently, new connections were unable to be established and timed out.

This behavior is typical when using a development-oriented server configuration or a limited worker/backlog setup, where the number of simultaneous request handlers is constrained.

**Solution**

Switching from the built-in server to a production-grade WSGI server like Gunicorn allows the platform to utilize Process Parallelism.

By configuring Gunicorn with multiple workers, the application can process multiple requests simultaneously rather than one after another. This transforms the bottleneck from a 'software queue' into a 'hardware limit.'


### Auth Flow (`auth.js`)

Next i decided to create a load test for basic authflow, this means `registration`, `login` and `logout`, i used sleep time of 2-4 seconds between user transactions to simulate somewhat realistic usage. In the test users were ramped up to required 50 in the period of 2 minutes, then ramped up even higher to 75 in period of 1 minute and finally ramped down. Total duration of the test was 3.5minutes and during that time 3093 http requests were done with TPS of 14 of the required 10 with the error rate of 0%. Response times for the 90% of the user requests were just above 200ms from the required 2 seconds, while this test was obviously heavier for the CPU, during this test total CPU system usage peaked somewhere around 60%.

**Summary**

* Reponse Time
    * Requirement: 90% < 2s
    * Result: 206ms
* Concurrent Users
    * Requirement: 50 users
    * Result: 75+ users
* Min Throughput
    * Requirement: 10 TPS
    * Result: 14 TPS
* Success Rate
    * Requirement: 98%+
    * Result: 100%
* Expected Throughput
    * Normal load (~50 users): ~10 requests/sec
    * Peak sustained load (~75 users): ~14 requests/sec


### Stress Test (`auth-stress.js`)

Since limits were not found in the realistic test which went even higher than the required 50 users, i created stress test for this as well. In this test i increased the number of users to 400 within the period of 5 minutes, total system CPU usage exceeded 90% around 120 concurrent users while still staying well below the required 2 seconds of p(90) response times. Bottleneck for this test ended up being the same as for the `browse` test, around at 360 concurrent users I/O errors started appearing, maximum response times for the stress test ended up being 802mx with p(90) of 494ms.


### Cart Functionalities (`cart.js`)

In this test, i simulated user usage where users first navigate to book detail pages, add the book to cart and then followed up with following scenarios:

* 40% chance to add another book into the cart
    * if another book is added, 50% chance to remove the previous book from the cart
* 30% chance to increase the quantity of the initial book
* finally navigating to cart page and fetching book suggestions for the user from the backend

Sleep time of 2-4seconds were used between individual user interractions where it makes realistically sense.

Test lasted 2 minutes and scaled to 100 users during that time, total of 3668 http_requests were made to the backend with 28 TPS and error rate of 0%, avg response time was 20ms and p(90) was under 26ms. No meaningfull CPU or memory load was noted during the test.

**Summary**

* Reponse Time
    * Requirement: 90% < 2s
    * Result: 26ms
* Concurrent Users
    * Requirement: 50 users
    * Result: 100+ users
* Min Throughput
    * Requirement: 10 TPS
    * Result: 28 TPS
* Success Rate
    * Requirement: 98%+
    * Result: 100%
* Expected Throughput
    * Normal load (~50 users): ~28 requests/sec
    * Peak sustained load (~100 users): ~60 requests/sec

### Stress Test (`cart-stress.js`)

For the stress test, i ramped up users by 100 per minute, similarly to previous stress tests the bottleneck ended up I/O errors that started occuring around 490 concurrent users, CPU and Memory loads were good at this stage with overall system CPU load around 30-40% and application CPU load around 2 threads. 

From the tests performed, registering and logging in are by the far most CPU heavy tasks.



## **Student can explain...**


### Student can explain CIA (Confidentiality, Integrity, Availability) principles.

* **Confidentiality**

Confidentiality ensures that sensitive information is only accessed by **authorized** individuals. It is about keeping secrets "secret" from those who shouldn't see them. For example limiting access with password or other identity checks.

* **Integrity**

Guarantees that data is trustworthy, accurate, and has not been altered or tampered with by unauthorized parties during storage or transmission. Measures include file permissions, hashing, and digital signatures.

* **Availability**

Guarantees that information and systems are accessible to authorized users when needed. This involves maintaining hardware, repairing infrastructure, and using data backups.

### Student can explain the importance of semantic HTML for accessibility.

Semantic HTML is the practice of using HTML tags to describe also their meaning, not just their appearance.

Tags like `<header>`, `<nav`, `<main>` act as a map. Screen readers, which are assistive tools primarly for blind people, allow users to jump directly to the "navigation" or "main content". If only `<div>` tags were to be used the map would be blank and users would have to listen the whole page from top to bottom. Also when you use semantig `<button>` tag, the browser automatically makes it clickable via the "Enter" or "Space" keys, if instead `<div>` would be used and just styled to look like a button, a keyboard-only user won't be able to interact with it in the same way.

## Extras

### Dockerization

To test the dockerized version, simply run `docker compose up --build` at the root of the project (where docker-compose.yml is located). As a preparation turn off any previous application related features with `./stop_all.sh` and i also suggest to shut down any local postgres services so the ports wont overlap, `systemctl stop postgresql`, also in the `backend/.env` **comment out** the `POSTGRES_HOST=localhost` and **uncomment** `POSTGRES_HOST=postgres` and `CELERY_BROKER_URL=amqp://guest:guest@rabbitmq:5672//`

For docker there is a premade admin account with following credentials:
* admin@admin.com
* secureadminpass123

Testing the stripe payment functionality, you need to run the `Stripe CLI` in another terminal, it is not part of the application itself, rather it is a testing tool for the Stripe which enables us to receive webhooks to dev environment:

* **@backend:**
    * `source venv/bin/activate` (if you already do not see `(venv)` at the start of the cmd line)
    * `stripe listen --forward-to localhost:8000/api/payments/webhook/`
        * After the testing you can run `pkill -f "stripe listen --forward-to"`

### Extra extras

* Order state is preserved to both logged in and guest users if they navigate elsewhere during the order process.
* Both logged in and guest users can cancel created order before payment.
* Orders that failed payment or are stuck at pending state due to for example creating order but not following through the payment are automatically canceled after a certain period and items are restocked (for testing purposes this is set to couple of minutes).
* Implemented a task that simulates order shipment, this changes automatically the status of the paid order to `processed` after couple of minutes after successful payment, and again after couple of minutes to `shipped`, at this point the tracking code is generated and added to the my orders page.
* From time to time carts are cleaned up from the database, this includes carts that have been empty over 30 minutes and carts that havent been updated in 48 hours.
* Added more status updates via email than the task required.