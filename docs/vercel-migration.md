
• Yes—but I would not deploy the repository to Vercel unchanged.

  The Vue frontend is an excellent fit for Vercel’s free Hobby plan. The complete Docker Compose architecture is not: Vercel cannot run your
  continuously running PostgreSQL, Redis, RabbitMQ, Celery worker, and Celery Beat containers. The limiting factor is the runtime model, not the
  project’s size.

  ## Practical options

   Approach                                               Feasibility         Effort    Demonstrates
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  ━━━━━━━━━━━━━━━━  ━━━━━━━━━━━━━  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   Vue frontend with mocked demo data                       Excellent            Low    UI, catalog, cart, checkout, admin screens
  ──────────────────────────────────────────────────  ────────────────  ─────────────  ────────────────────────────────────────────
   Vue on Vercel, Django/container stack elsewhere     Best full demo         Medium    Nearly the complete application
  ──────────────────────────────────────────────────  ────────────────  ─────────────  ────────────────────────────────────────────
   Vue and modified Django both on Vercel                    Possible    Medium–high    Most synchronous application behavior
  ──────────────────────────────────────────────────  ────────────────  ─────────────  ────────────────────────────────────────────
   Existing Docker Compose stack entirely on Vercel      Not possible              —    —

  ## Why the complete stack does not map cleanly

  Vercel now officially supports Django through Python Functions, including automatic Django detection. That means the Django API itself can
  technically run there. Python functions currently allow a 500 MB uncompressed bundle, 2 GB memory on Hobby, and executions up to five minutes, so
  your API is probably not “too big.” Django support (https://vercel.com/changelog/zero-configuration-django-support), Python runtime
  (https://vercel.com/docs/functions/runtimes/python), function limits (https://vercel.com/docs/functions/limitations).

  However:

  - PostgreSQL must be an external managed database.
  - RabbitMQ cannot run on Vercel.
  - Celery workers and Celery Beat cannot remain running between requests.
  - Redis must be external or removed from the demo configuration.
  - Uploaded media cannot use backend/media because functions have a read-only filesystem, apart from temporary /tmp storage. Vercel runtime filesystem
    (https://vercel.com/docs/functions/runtimes)

  - Your unpaid-order cleanup schedule cannot run every few minutes using Hobby cron: Hobby cron jobs run at most once per day. Vercel cron
    restrictions (https://vercel.com/docs/cron-jobs/manage-cron-jobs)

  - Database connections need to be serverless-friendly and carefully closed or pooled.

  Vercel has a queue product that could theoretically replace RabbitMQ/Celery, but it is currently Beta and would require redesigning the existing
  Python task integration. For a recruiter demo, that is probably unnecessary complexity. Vercel Queues (https://vercel.com/docs/queues)

  ## My recommendation

  Use Vercel for the Vue frontend and choose one of these demo strategies:

  ### 1. Lowest-effort recruiter demo

  Deploy only the frontend and add a VITE_DEMO_MODE=true implementation that uses seeded browser-side data.

  It could demonstrate:

  - Catalog search, facets, and suggestions
  - Guest and authenticated cart behavior
  - Checkout steps
  - Simulated successful and failed Stripe payments
  - Order history and cancellation
  - Admin product, order, refund, and user-management screens

  Add a visible banner saying:

  > Portfolio demo — actions use seeded demonstration data. The production implementation uses Django, PostgreSQL, Redis, RabbitMQ, Celery, and Stripe.

  This is reliable, fast, costs nothing, and lets recruiters explore the application without registration or third-party credentials. Link the
  repository and architecture diagram so the real backend engineering remains visible.

  ### 2. Best technical demonstration

  Put the Vue frontend on Vercel, but run the existing Django, Celery, RabbitMQ, and related services on a container-capable host. Use managed
  PostgreSQL/Redis if necessary.

  This preserves almost all of your architecture and requires fewer application changes. Vercel would route the browser to the external API, requiring
  proper CORS, cookie, CSRF, and HTTPS configuration because frontend and backend would no longer share one origin.

  ### 3. Mostly-Vercel deployment

  Run both Vue and Django on Vercel, with an external PostgreSQL database, but create a simplified demo settings module:

  - Disable RabbitMQ and Celery.
  - Run harmless notification tasks synchronously or suppress email delivery.
  - Process Stripe test webhooks directly in the request, or simulate payment outcomes.
  - Disable frequent automatic order expiration.
  - Use static seeded images or external object storage.
  - Remove Redis-dependent caching or point it to an external serverless Redis service.
  - Run migrations and seed demo data through a separate controlled command.
  - Reset demo data periodically from outside Vercel or through a protected endpoint.

  This would demonstrate the real Django models, authentication, catalog, carts, row-locking order creation, database persistence, and most API
  behavior. It would not faithfully demonstrate your asynchronous infrastructure.

  ## Important project-specific concerns

  Before any public deployment, remove the development credentials currently committed in docker-compose.yml. Even if they are only local defaults,
  publicly visible hardcoded Django, PostgreSQL, cryptography, and administrator credentials are a poor portfolio signal. Configure secrets through
  environment variables and rotate anything that may have been used elsewhere.

  Also consider:

  - Provide a dedicated demo account rather than publishing an administrator password in the README.
  - Prevent recruiters from permanently deleting shared demo data.
  - Use Stripe test mode only.
  - Disable real email sending.
  - Add rate limits and CAPTCHA only where they do not obstruct evaluation.
  - Reset the database regularly.
  - Keep encrypted-field keys stable across function deployments.
  - Place the Vercel function in the same region as the database to reduce latency.

  The Hobby plan is intended for personal, non-commercial projects, so a personal recruiter portfolio is consistent with its intended use. Vercel Hobby
  plan (https://vercel.com/docs/plans/hobby), Vercel terms (https://vercel.com/legal/terms)

  My preferred route would be: Vercel-hosted Vue demo with seeded/mock behavior, plus an architecture page explaining and linking to the real Django/
  Celery/PostgreSQL implementation. If backend interaction is essential, use Vercel for Vue and a container-capable service for the backend rather than
  restructuring the application around serverless functions.