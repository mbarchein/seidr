# The web page of Seiðr: static files, no privileges, port 8080.
FROM nginxinc/nginx-unprivileged:stable-alpine
ARG REL=dev
LABEL org.opencontainers.image.title="Seiðr" org.opencontainers.image.description="A game for the ZX Spectrum 128K, to play in the browser" org.opencontainers.image.source="https://github.com/mbarchein/seidr" org.opencontainers.image.version="rel-$REL"
# one worker is plenty, and all fits in 32 MB
USER root
RUN sed -i -E 's/^worker_processes .*/worker_processes 1;/; s/worker_connections .*/worker_connections 512;/' /etc/nginx/nginx.conf && nginx -t 2>/dev/null; grep -q '^worker_processes 1;' /etc/nginx/nginx.conf
USER nginx
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY public /site
HEALTHCHECK --interval=60s --timeout=5s --start-period=10s --start-interval=1s CMD wget -qO- http://127.0.0.1:8080/healthz >/dev/null || exit 1
