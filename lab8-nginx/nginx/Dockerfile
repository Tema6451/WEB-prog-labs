FROM nginx:1.27-alpine

RUN apk add --no-cache openssl \
    && mkdir -p /etc/nginx/certs \
    && openssl req -x509 -nodes -newkey rsa:2048 \
       -keyout /etc/nginx/certs/server.key \
       -out /etc/nginx/certs/server.crt \
       -days 365 -subj "/CN=localhost"

COPY conf.d/app.conf /etc/nginx/conf.d/default.conf
COPY static/ /usr/share/nginx/html/static/