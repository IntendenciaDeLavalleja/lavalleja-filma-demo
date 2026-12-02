# syntax=docker/dockerfile:1
FROM node:24-bookworm-slim AS build-source
WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY astro.config.mjs tsconfig.json ./
COPY src/ ./src/
COPY public/ ./public/

FROM build-source AS build-full-stack
ARG SITE_URL
ENV SITE_URL=${SITE_URL} PUBLIC_STATIC_DEMO=false
RUN npm run build

FROM build-source AS build-demo
ARG SITE_URL=https://demo.filma.lavalleja.uy
ENV SITE_URL=${SITE_URL} PUBLIC_STATIC_DEMO=true
RUN npm run build

FROM nginx:1.30-alpine AS web-runtime
EXPOSE 80
HEALTHCHECK --interval=15s --timeout=4s --start-period=10s --retries=4 \
    CMD wget -q -O /dev/null http://127.0.0.1/health || exit 1

FROM web-runtime AS full-stack
COPY deploy/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build-full-stack /app/dist/ /usr/share/nginx/html/

FROM web-runtime AS demo
COPY deploy/nginx.demo.conf /etc/nginx/conf.d/default.conf
COPY --from=build-demo /app/dist/ /usr/share/nginx/html/
