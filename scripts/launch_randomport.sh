#!/bin/bash

set -e

mkdir -p logs/{ssh,http,ftp,telnet,smtp}

while true; do

echo "[*] Cleaning containers..."

docker rm -f deception_ssh \
deception_http \
deception_ftp \
deception_telnet \
deception_smtp 2>/dev/null || true

TIMESTAMP=$(date +%s)

RAND_SSH_PORT=$((RANDOM%10000+10000))
RAND_HTTP_PORT=$((RANDOM%10000+20000))
RAND_FTP_PORT=$((RANDOM%10000+30000))
RAND_TELNET_PORT=$((RANDOM%10000+40000))
RAND_SMTP_PORT=$((RANDOM%10000+50000))

echo "[+] Starting Honeypots..."

# SSH (FIXED PATH)
docker run -d \
--name deception_ssh \
-p $RAND_SSH_PORT:22 \
-v $(pwd)/logs/ssh:/log \
deception_ssh \
bash -c "tcpdump -U -i eth0 -s 0 port 22 -w /log/ssh_${TIMESTAMP}.pcap & /usr/sbin/sshd -D"

# HTTP
docker run -d \
--name deception_http \
-p $RAND_HTTP_PORT:80 \
-v $(pwd)/logs/http:/log \
deception_http \
bash -c "tcpdump -U -i eth0 -s 0 port 80 -w /log/http_${TIMESTAMP}.pcap & apachectl -D FOREGROUND"

# FTP
docker run -d \
--name deception_ftp \
-p $RAND_FTP_PORT:21 \
-p 40000-40010:40000-40010 \
-v $(pwd)/logs/ftp:/log \
deception_ftp \
bash -c "tcpdump -U -i eth0 -s 0 port 21 -w /log/ftp_${TIMESTAMP}.pcap & vsftpd /etc/vsftpd.conf"

# TELNET (FIXED PATH)
# TELNET (FINAL FIX)

docker run -d \
--name deception_telnet \
-p $RAND_TELNET_PORT:23 \
-v $(pwd)/logs/telnet:/log \
deception_telnet \
bash -c "tcpdump -U -i eth0 -s 0 port 23 -w /log/telnet_${TIMESTAMP}.pcap & /usr/sbin/inetutils-inetd -d"

# SMTP (KEEP ALIVE FIX)
docker run -d \
--name deception_smtp \
-p $RAND_SMTP_PORT:25 \
-v $(pwd)/logs/smtp:/log \
deception_smtp \
bash -c "tcpdump -U -i eth0 -s 0 port 25 -w /log/smtp_${TIMESTAMP}.pcap & service postfix start && tail -f /var/log/mail.log"

echo "[*] Rotation complete."

sleep 600

done