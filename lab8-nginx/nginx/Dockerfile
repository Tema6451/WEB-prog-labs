FROM alpine/openssl AS certs
RUN mkdir -p /certs && openssl req -x509 -nodes -newkey rsa:2048 \
    -keyout /certs/server.key \
    -out /certs/server.crt \
    -days 365 -subj "/CN=localhost"

FROM nginx:1.27-alpine
COPY --from=certs /certs /etc/nginx/certs
COPY conf.d/app.conf /etc/nginx/conf.d/default.conf
COPY static/ /usr/share/nginx/html/static/