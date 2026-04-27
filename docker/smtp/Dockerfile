FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

# Stable mirror
RUN sed -i 's/archive.ubuntu.com/mirrors.edge.kernel.org/g' /etc/apt/sources.list

RUN apt-get update && apt-get install -y \
    postfix \
    tcpdump \
    net-tools

# Configure postfix
RUN postconf -e "myhostname = honeypot.local"
RUN postconf -e "mydestination = localhost"

# Create log file
RUN touch /var/log/mail.log

EXPOSE 25

CMD ["bash", "-c", "service postfix start && tail -f /var/log/mail.log"]