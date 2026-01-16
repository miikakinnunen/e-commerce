# Dot-com-retail

## Table of Contents
1. [Overview](#overview)

2. [Setup Instructions](#setup-instructions)

3. [Usage Guide](#usage-guide)

4. [Student can explain...](#student-can-explain)

## **Overview**

This is the second task in the **advanced fullstack** specialization, goals of the first task was to create a foundation for a e-commerce platform, this meannt that the task focused primarly on the backend features like:

* Implementing an database
* Adding features to support user registration, logging in and out
* Adding authentication and authorization features like JWT's, CAPTCHA's, 2FA's and OAuth's.
* Creating a product catalog for the database which can be queried with multitude of varying search parameters.
* Adding automated tests for some of the key elements of the project.

This task focused on mostly on building features like:

* Adding a shopping cart
* Creating Order and Checkout processes
* Implementing Payment system

As the first and second task revolve mostly around functionality of the application, the UI side of things are crude at this stage, the third task is focuses more on the customer facing UI.

### Project ERD

![alt text](dot-com-retail-erd2.png)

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
            * This should prompt you with a email and password, remember these.
    


### **Frontend**

* **@`/frontend`**
    * `npm install`
    * `touch .env`


### **Env secrets and ID's**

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




## **Usage Guide**

### Navigation

* At the root of the procjet you will find two scripts you can use to run and stop the application:
    * `./start_all.sh` to run everything related
        * Once you start the services, you should be able to receive `STRIPE_WEBHOOK_SECRET` as a response from Stripe in the terminal, it should look something like this `> Ready! You are using Stripe API Version [2025-10-29.clover]. Your webhook signing secret is whsec_e870efb10cff130d3`, copy the secret value into the `backend/.env` and restart services (`./stop_all.sh` --> `./start_all.sh`)
    * `./stop_all.sh` to stop processes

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


### Automated tests

Tests are located at `/backend/tests`, to run the automated tests:

* @`/backend`
    * `pytest`
    * `pytest --cov=.` if you want coverage



## **Student can explain...**


### Student can explain the concept of PCI DSS compliance and why sensitive payment data should not be stored on application servers.

**PCI DSS** stands for **Payment Card Industry Data Security Standard**. It is a mandatory set of security standards designed to ensure that all companies that process, store, or transmit cardholder data maintain a secure environment.

**Key Concepts**

* **Cardholder Data (CHD):** Generally includes the Primary Account Number (PAN) (the 16-digit card number), cardholder name, and expiration date/service code.

* **Sensitive Authentication Data (SAD):** Includes the full contents of the magnetic stripe (or equivalent data), the Card Verification Value (CVV/CVC), and PIN/PIN block. SAD must NEVER be stored after authorization, even if encrypted.

* **Scope:** Any system component that processes, stores, or transmits CHD is considered "in scope" for PCI DSS compliance. This includes network devices, servers, applications, and storage.

**Why Avoid Storing Payment Data on Application Servers**

The core reason is to reduce risk and minimize compliance burden.

* **Scope Reduction:** Storing CHD on your application server brings that entire system (database, OS, logs) into the full scope of PCI DSS compliance, which is complex and expensive to maintain. By not storing data, you dramatically reduce your compliance scope.

* **Security and Risk:** An application server is a common target for breaches (e.g., SQL injection). If sensitive data is stored there, a successful attack compromises thousands of cards.

* **Tokenization:** The modern, secure approach is to use a third-party payment processor (like Stripe). Your application sends card data directly to the processor, which stores it in a secure vault and returns a useless token to your application for future use. This means your servers never touch the sensitive data.

### Student can explain their approach to testing cart functionality, checkout flows, and payment integration.

Approach was pretty straightforward, i started building things from bottom to up and ensuring each step that the previous steps were working before moving to the next ones, i build backend and frontend pretty simultaneously, so frontend was pretty much my means to verify everything worked as the way i intented.

## Extras

### Dockerization

To test the dockerized version, simply run `docker compose up --build` at the root of the project (where docker-compose.yml is located). As a preparation turn off any previous application related features with `./stop_all.sh` and i also suggest to shut down any local postgres services so the ports wont overlap, `systemctl stop postgresql`, also in the `backend/.env` **comment out** the `POSTGRES_HOST=localhost` and **uncomment** `POSTGRES_HOST=postgres` and `CELERY_BROKER_URL=amqp://guest:guest@rabbitmq:5672//`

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
* Added more status updates via email than the task required.