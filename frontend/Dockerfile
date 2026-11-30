# =============================================================================
# Dockerfile — Frontend (Production)
# =============================================================================
# WHAT CHANGED FROM DEV:
#   Dev:  npm run dev --host 0.0.0.0 (Vite dev server, hot reload, no build)
#   Prod: Multi-stage build — Vite builds to static files, Nginx serves them
#
# WHY MULTI-STAGE:
#   Stage 1 (builder): Node.js environment compiles Vue/TS → plain HTML/CSS/JS
#   Stage 2 (runtime): Tiny Nginx image serves those static files
#   The final image has NO Node.js, NO source code, NO npm — just Nginx + dist/
#   This makes the image much smaller and has a smaller attack surface.
#
# WHERE THIS RUNS:
#   - On the Frontend VM only
#   - Nginx serves static files on port 80 internally
#   - Application Gateway handles SSL and proxies 443 → this VM's port 80
#   - No backend code runs here at all
#
# HOW ROUTING WORKS:
#   - All requests for /api/* are handled by Application Gateway routing rules
#     which forward them to the Backend VM — the frontend never talks to backend
#   - All other requests (/, /books, /cart etc.) come to this VM
#   - Nginx serves index.html for all routes (Vue Router handles client-side routing)
# =============================================================================

# =============================================================================
# Stage 1 — Build
# =============================================================================
# Node.js environment only exists in this stage.
# Nothing from this stage ends up in the final image except the /app/dist folder.
# =============================================================================
FROM node:20 AS builder

WORKDIR /app

# Copy package files first — npm install layer is cached unless these change
COPY package.json package-lock.json ./
RUN npm install

# Copy all source code
COPY . .

# =============================================================================
# Build the Vue app
# =============================================================================
# Vite reads VITE_* variables from the environment at BUILD TIME and bakes
# them into the JS bundle. This means VITE_API_URL must be set correctly
# when running docker build, not when starting the container.
#
# We set VITE_API_URL="" (empty) here so the app uses relative /api paths.
# Relative paths work because Application Gateway routes /api/* to backend
# and everything else to frontend — both behind the same domain/IP.
# This means the frontend never needs to know the backend's address.
# =============================================================================
ARG VITE_API_URL=""
ARG VITE_RECAPTCHA_SITE_KEY=""
ARG VITE_GOOGLE_CLIENT_ID=""
ARG VITE_GEOAPIFY_KEY=""
ARG VITE_STRIPE_PUBLIC_KEY=""
ENV VITE_API_URL=$VITE_API_URL \
    VITE_RECAPTCHA_SITE_KEY=$VITE_RECAPTCHA_SITE_KEY \
    VITE_GOOGLE_CLIENT_ID=$VITE_GOOGLE_CLIENT_ID \
    VITE_GEOAPIFY_KEY=$VITE_GEOAPIFY_KEY \
    VITE_STRIPE_PUBLIC_KEY=$VITE_STRIPE_PUBLIC_KEY

RUN npm run build
# Output is in /app/dist — plain HTML, CSS, JS files

# =============================================================================
# Stage 2 — Runtime
# =============================================================================
# Final image is just Nginx + the built files. No Node.js here.
# =============================================================================
FROM nginx:alpine

# Copy built Vue files from Stage 1 into Nginx's default serving directory
COPY --from=builder /app/dist /usr/share/nginx/html

# Copy our Nginx config (defined separately — see nginx.frontend.conf)
# This replaces Nginx's default config with one that handles Vue Router correctly
COPY nginx.frontend.conf /etc/nginx/conf.d/default.conf

# Nginx serves on port 80
# Application Gateway handles SSL — this VM only speaks HTTP internally
EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]