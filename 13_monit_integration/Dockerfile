FROM debian:bookworm-slim
RUN apt-get update \
    && apt-get install -y --no-install-recommends monit nginx python3 ca-certificates \
    && rm -rf /var/lib/apt/lists/*
COPY monitrc /etc/monit/monitrc
COPY send_mail.py /usr/local/bin/send_mail.py
COPY demo.py /usr/local/bin/demo.py
RUN chmod 600 /etc/monit/monitrc && monit -t
CMD ["monit", "-I", "-c", "/etc/monit/monitrc"]
