# The web page of Seiðr: static files, no privileges, port 8080.
FROM nginxinc/nginx-unprivileged:stable-alpine
LABEL org.opencontainers.image.title="Seiðr" org.opencontainers.image.description="A game for the ZX Spectrum 128K, to play in the browser" org.opencontainers.image.source="https://github.com/mbarchein/seidr" org.opencontainers.image.version="rel-1"
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY public /site
HEALTHCHECK --interval=60s --timeout=5s --start-period=10s --start-interval=1s CMD wget -qO- http://127.0.0.1:8080/healthz >/dev/null || exit 1
