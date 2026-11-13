FROM debian:bookworm-slim AS packages

# Keep the SIP server, modules and SQL schema on the same package version.
RUN apt-get update && apt-get install -y --no-install-recommends \
    kamailio \
    kamailio-mysql-modules \
    kamailio-tls-modules \
    kamailio-websocket-modules \
    mariadb-client \
    && rm -rf /var/lib/apt/lists/*

FROM mariadb:10.11 AS database
COPY --from=packages /usr/share/kamailio/mysql/standard-create.sql /docker-entrypoint-initdb.d/01-standard.sql
COPY --from=packages /usr/share/kamailio/mysql/auth_db-create.sql /docker-entrypoint-initdb.d/02-auth-db.sql
COPY --from=packages /usr/share/kamailio/mysql/usrloc-create.sql /docker-entrypoint-initdb.d/03-usrloc.sql

FROM packages AS sip
WORKDIR /etc/kamailio
COPY kamctlrc /etc/kamailio/kamctlrc

# Expose standard SIP, WS, and WSS ports
EXPOSE 5060/udp 5060/tcp 4443/tcp 8080/tcp

CMD ["/usr/sbin/kamailio", "-DD", "-E", "-f", "/etc/kamailio/kamailio.cfg"]
