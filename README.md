# E-commerce platform

A containerized, e-commerce system modeling production-grade transactional workflows.

## Table of Contents

1. [Overview](#overview)

2. [Setup Instructions](#setup-instructions)

3. [Guide to getting keys (optional)](#guide-to-getting-keys)

4. [Testing & Performance](#testing-and-performance)

5. [Cloud Deployment - Microsoft Azure](#cloud-deployment--microsoft-azure)

## **Overview**

This project is a full-stack e-commerce platform designed and implemented from the ground up. It models a production-style commerce system, covering secure authentication, catalog management, transactional checkout, asynchronous payment processing, administrative tooling, and operational considerations such as background task processing and load testing.

The platform emphasizes:
* Transactional integrity
* Security best practices
* Asynchronous workflows
* Clear separation of concerns
* Infrastructure portability via containers


**Tech Stack**

* Backend
    * Python
    * Django
    * PostgreSQL
    * Celery (asynchronous task processing)
    * RabbitMQ (message broker)
    * Redis

* Frontend
    * Vue
    * TypeScript
    * Tailwind CSS

* Infrastructure
    * Docker & Docker Compose
    * Terraform (Infrastructure as Code)
    * Environment-based configuration
    * Containerized services
    * Stripe Webhooks(decoupled via message queue)

* Testing & Performance
    * PyTest, k6

**Key Features**

* **Security & Auth**
    * **Authentication:** Dual-method login with email/password or OAuth
    * **Token Strategy:** JWT with Access/Refresh token rotation.
    * **MFA:** Optional 2FA and CAPTCHA protected registration
    * **Protection:** Rate limiting (Token Bucket) and input validation.

* **Commerce Flow**
    * **Catalog:** Faceted catalog search with dynamic suggestions
    * **Cart:** Persistent carts (authenticated users) and session-based guest carts
    * **Orders:** Stock validation and atomic order reservations
    * **Payments:** Stripe Payment Intents are created during the checkout flow (Sandbox mode). Incoming Stripe webhooks are decoupled via RabbitMQ to ensure reliability and consistency under high traffic.
    * **Automated email notifications for:**
        - Order creation
        - Payment success/failure
        - Shipment updates
    * **Reviews:** Review eligibility enforced by order fulfillment status

* **Logged in user access**
    * **Profile:** Logged in users can access profile page where they can manage their current default address information, password changes and toggle 2FA.
    * **My Orders:** Logged in users see their past orders as well as cancel orders that have not been processed yet.

* **Admin Dashboard**
    * **Product Management:** Full CRUD for products, categories, shipping options.
    * **User accounts:** Ability to view user accounts, change user roles and delete user accounts.
    * **Order Management:** Ability to view all orders, change their status, create order cancelations and partial or full refunds.
    * **Moderation:** Review management, ability to remove irrelevant reviews.
    * **Bulk Upload:** Supports JSON and CSV bulk uploads for products.

* **Performance & Testing**
    * Compliant with WCAG 2.1 Level A and follows SEO practices
    * Comprehensive automatic tests using PyTest
    * Loadtests performed to simulate realistic usage flow as well as stress scenarios.

* **Cloud Infrastructure**
    * Provisioned on Microsoft Azure using Terraform across 11 resource files
    * Application Gateway with SSL termination and path-based routing
    * Network-isolated managed PostgreSQL and Redis (no public internet exposure)
    * Multi-stage Docker builds — development and production images separated
    * Django settings split across base / development / production environments

### Project ERD

![Entity relationship diagram](docs/ERD.png)

## **Setup Instructions**

```sh
git clone https://github.com/miikakinnunen/e-commerce
cd e-commerce
bash scripts/setup-local.sh
docker compose up --build
```

Open https://localhost:5173. The setup script uses OpenSSL to generate local TLS certificates and writes unique development credentials to the ignored root `.env`. The admin email is `admin@admin.com`. Its password is the `DJANGO_SUPERUSER_PASSWORD` value in that file. If PostgreSQL is already running on port 5432, stop it before starting Compose.

If you already have a Compose database volume, keep its current database password in `.env` until you change the database role's password. Django only uses the generated admin password when it first creates the account. Keep any existing encryption key needed to read development data.

- [API reference](docs/api-endpoints.md)
- [Vercel migration notes](docs/vercel-migration.md)
- [CSV and JSON book import examples](docs/examples/)

Most of the project will work fine with just this, but certain key services wont because they require keys / secrets from their service provider, these include:

* Password recovery & email notifications
* reCAPTCHA on registration
* Google OAuth
* Geoapify (Address reliability verifications on order creation)
* Stripe (order payment)

Most crucial piece that wont work without these keys is order creation and payment.

It is optional, but if you want to test all aspects of the project, you need to get related keys from these providers, i include specific guide on the next section, getting and using those is 100% free.

## **Guide to getting keys**

Add integration credentials to the ignored `.env` at the repository root. Values prefixed with `VITE_` are published to the browser. Use public site keys, client IDs, and publishable keys for those variables.

**Enabling SMTP for password recovery & email notifications (notifications already used during order creation)**

**If you already have 2-step verification enabled, skip to step 5**
1. Go to your Google Account (https://myaccount.google.com)
2. In the left navigation panel, click **Security**
3. Under "Signing in to Google", click **2-Step Verification**
4. Follow the on-screen steps to set up 2-step Verification.
5. Navigate to: https://myaccount.google.com/apppasswords
    * Set any name to `App name` field and click `Create`
    * Copy the code and insert into to `.env`:
        * Field: `EMAIL_HOST_PASSWORD='xxxx xxxx xxxx xxxx'` (wrap the password with `' '`)
        * Field `EMAIL_HOST_USER=your-email-here` set the google account email here.

**reCAPTCHA**

1. Go to Google reCAPTCHA admin console: https://www.google.com/recaptcha/admin/create
2. Register a new site:
    * Choose reCAPTCHA Challenge v2 

3. Enter domains:
    * `localhost` and `127.0.0.1`
4. Accept terms → Submit.
5. Copy: 
    * Secret key → goes to `.env` --> `RECAPTCHA_SECRET_KEY=your-secret-here`
    * Site key → goes to `.env` --> `VITE_RECAPTCHA_SITE_KEY=your-key-here`

**Google OAuth**

1. Navigate to https://console.cloud.google.com/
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
    * `.env` -->
        * `GOOGLE_CLIENT_ID=<your-id>`
        * `GOOGLE_CLIENT_SECRET=GOCSPX-<your-secret>`
        * `VITE_GOOGLE_CLIENT_ID=<your-id>`

**Geoapify**

1. Navigate to https://myprojects.geoapify.com/login
2. Register if not existing account
3. Verify email
4. Create a Project
    * This creates automatically an API key, copy that and set it into:
        * `.env` --> `GEOAPIFY_API_KEY=<your-key>`
        * `.env` --> `VITE_GEOAPIFY_KEY=<your-key>`

**Stripe**

1. Navigate to https://dashboard.stripe.com/login
2. Register if not existing account
3. Proceed with setup to the point when you can access `Sandbox` mode
4. In `Sandbox`, at the bottom of the screen you can `developers` menu, at the bottom of the overview tab you can find `Publishable key` and `Secret key`.
    * `.env` --->
        * `STRIPE_PUBLIC_KEY=<your-pk-test-key>`
        * `STRIPE_SECRET_KEY=<your-sk-test-key>`
        * `VITE_STRIPE_PUBLIC_KEY=<your-pk-test-key>`
5. Stripe CLI:
    * Navigate to https://docs.stripe.com/stripe-cli/install and follow your OS instructions
        * perform `stripe login` (in terminal) and pairing between your account and computer

Testing the stripe payment functionality, you need to run the `Stripe CLI` in another terminal, it is not part of the application itself, rather it is a testing tool for the Stripe which enables us to receive webhooks to dev environment:

* `stripe listen --forward-to https://localhost:8000/api/payments/webhook/ --skip-verify`
    * When you run this, it will print `webhook signing secret` in the terminal, please copy this and insert it into `.env` ---> `STRIPE_WEBHOOK_SECRET=<your-signing-secret>`

After this run `docker compose up --build` and all aspects should be functional.

* Stripe provides multiple test cards to check for different response scenarios, during payment click `Card` and use following test card numbers:
    * **Successful payment:** `4242 4242 4242 4242`
    * **Card Declined:** `4000 0000 0000 0002`
    * **Insufficient Funds:** `4000 0000 0000 9995`
    * **Expired Card:** `4000 0000 0000 0069`
    * For all cards use any expiration date in the future and any random CSV number (three digits).


## Testing and Performance

### Automated Testing

The backend includes a comprehensive suite of Pytest tests covering the following:

* **Unit Tests**
    * Product Data Model - verifies correct data structure and validation.
    * Cart Functionality - ensures accurate item management and total calculations.
    * Order Summary Calculations - confirms precise pricing and shipping calculations.
    * JWT Token Handling - tests token generation, validation and expiration.
    * User Input Validation - verifies proper handling of various input scenarios.
* **API Integration Tests**
    * API Endpoints - Validates correct responses and error handling for all endpoints.
    * Database Operations - ensures proper data persistence and retrieval.

To run the tests: `docker compose exec backend pytest`


### Load Testing Analysis (k6)

I performed load testing both with scenarios that imitate realistic use and stress testing to identify bottlenecks. Tests can be found at `/backend/load-tests`

**Realistic usage results:**

| Scenario           | Load (Concurrent Users) | Throughput (TPS) | p(90) Latency | Success Rate |
|--------------------|-------------------------|------------------|---------------|--------------|
| Catalog Browsing   | 100+                    | 107              | 29ms          | 100%         |
| Auth Flow          | 75                      | 14               | 206ms         | 100%         |
| Cart Operations    | 100+                    | 28               | 26ms          | 100%         |


During stress tests, in all scenarios the primary bottleneck was `Web Server Connection Concurrency` rather than CPU or Memory, for example on `cart-stress.js` I/O timeouts started occurring around 480-490 concurrent users despite no meaningful CPU or Memory load. For production deployment, switching to a WSGI server like Gunicorn with multiple workers would allow the application to move from single-process queue to true process parallelism.


## Cloud Deployment — Microsoft Azure

The application has been deployed to Microsoft Azure using Terraform for infrastructure provisioning. The deployment demonstrates a production-oriented architecture with managed services, network isolation, and separated concerns across multiple VMs.

### Infrastructure Overview

| Resource | Purpose |
|---|---|
| Application Gateway (Standard_v2) | Single internet entry point — SSL termination, HTTP→HTTPS redirect, path-based routing |
| Frontend VM (Standard_D2ads_v7) | Nginx serving built Vue static files |
| Backend VM (Standard_D2ads_v7) | Nginx + Gunicorn + Django + RabbitMQ + Celery |
| Azure Database for PostgreSQL | Managed database in private subnet — no public internet access |
| Azure Cache for Redis | Managed Redis via private endpoint — no public internet access |
| Azure Blob Storage | Media file storage shared across backend services |
| Virtual Network (3 subnets) | Gateway subnet, public subnet, private subnet |

### Architecture

![Architecture diagram](./architecture.svg)

### Key Decisions

**Path-based routing over separate domains** — the Application Gateway routes `/api/*`, `/admin/*`, and `/static/*` to the backend VM and everything else to the frontend VM. Both share the same public IP and domain, eliminating CORS entirely since the browser sees one origin.

**Private subnet for the database** — PostgreSQL runs in a dedicated private subnet with VNet injection and no public IP. It is reachable only from within the VNet via private DNS resolution. Redis uses a private endpoint in the public subnet (the private subnet is fully delegated to PostgreSQL and cannot hold other resources).

**RabbitMQ and Celery co-located on the backend VM** — the free tier subscription has a 4 vCPU regional quota. `Standard_D2ads_v7` uses 2 vCPUs, leaving room for exactly two VMs. RabbitMQ and Celery share the backend VM as Docker containers communicating over Docker's internal network — no external networking involved.

**Multi-stage frontend Dockerfile** — the production frontend image is built in two stages: Node.js compiles Vue/TypeScript to static files, then a clean Nginx Alpine image serves them. The final image contains no Node.js or source code.

**Django settings split** — settings are split into `base.py`, `development.py`, and `production.py`. The production environment sets `DEBUG=False`, enforces SSL on the PostgreSQL connection, configures Azure Blob Storage for media files via `django-storages`, and reads `ALLOWED_HOSTS` and CORS origins from environment variables injected by Terraform at deploy time.

### Terraform

Infrastructure is fully defined as code across 11 `.tf` files covering networking, compute, database, cache, storage, and the Application Gateway. The deployment is designed for cost-controlled usage — all resources are provisioned with `terraform apply` and torn down with `terraform destroy` after testing.

A self-signed TLS certificate is generated by Terraform's `tls` provider and bundled into PFX format using the `pkcs12` provider, then uploaded to the Application Gateway — no manual certificate management required.