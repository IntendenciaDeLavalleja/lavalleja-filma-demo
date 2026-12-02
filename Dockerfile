# syntax=docker/dockerfile:1
FROM node:24-bookworm-slim AS build
WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY astro.config.mjs tsconfig.json ./
COPY src/ ./src/
COPY public/ ./public/

ARG SITE_URL
ENV SITE_URL=${SITE_URL}
RUN npm run build

FROM nginx:1.30-alpine
COPY deploy/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist/ /usr/share/nginx/html/
EXPOSE 80
HEALTHCHECK --interval=15s --timeout=4s --start-period=10s --retries=4 \
    CMD wget -q -O /dev/null http://127.0.0.1/health || exit 1
