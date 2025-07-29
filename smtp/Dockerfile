# FROM debian:stable-slim

# # Install packages and clean cache
# RUN apt-get update && \
#     DEBIAN_FRONTEND=noninteractive apt-get install -y \
#     postfix \
#     tcpdump \
#     inetutils-ping \
#     inetutils-inetd \
#     procps && \
#     mkdir -p /log /var/spool/postfix && \
#     rm -rf /var/lib/apt/lists/*

# # Configure postfix to avoid interactive prompts
# RUN echo "postfix postfix/mailname string honeypot.local" | debconf-set-selections && \
#     echo "postfix postfix/main_mailer_type string 'Internet Site'" | debconf-set-selections

# # Expose SMTP port
# EXPOSE 25

# # Startup: run postfix and tcpdump in background; keep container alive
# CMD bash -c "\
#     service postfix start && \
#     echo '[+] Postfix Started on Port 25'; \
#     tcpdump -U -i any port 25 -w /log/smtp_\$(date +%s).pcap & \
#     tail -f /dev/null"

FROM ubuntu:20.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && \
    apt-get install -y tzdata postfix tcpdump && \
    ln -fs /usr/share/zoneinfo/Asia/Kolkata /etc/localtime && \
    dpkg-reconfigure -f noninteractive tzdata && \
    mkdir -p /log && \
    chown -R root:root /log && \
    chmod -R 755 /log && \
    useradd -m -s /bin/bash user && \
    echo "user:password" | chpasswd && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

RUN echo "postfix postfix/main_mailer_type select Internet Site" | debconf-set-selections && \
    echo "postfix postfix/mailname string localhost" | debconf-set-selections && \
    echo "mydestination = localhost" >> /etc/postfix/main.cf && \
    echo "smtpd_recipient_restrictions = permit" >> /etc/postfix/main.cf && \
    echo "local_recipient_maps =" >> /etc/postfix/main.cf

CMD bash -c "tcpdump -U -i eth0 port 25 -w /log/smtp_$(date +%s).pcap 2>> /log/tcpdump_smtp.log & /usr/sbin/postfix start & sleep infinity"