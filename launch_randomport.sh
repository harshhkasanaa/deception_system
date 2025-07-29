# #!/bin/bash

# while true; do
#   echo "[*] Cleaning up old containers..."
#   docker rm -f deception_ssh deception_http deception_ftp deception_telnet deception_smtp &>/dev/null

#   RAND_SSH_PORT=$((RANDOM%10000+10000))
#   RAND_HTTP_PORT=$((RANDOM%10000+20000))
#   RAND_FTP_PORT=$((RANDOM%10000+30000))
#   RAND_TELNET_PORT=$((RANDOM%10000+40000))
#   RAND_SMTP_PORT=$((RANDOM%10000+50000))

#   mkdir -p logs/ssh logs/http logs/ftp logs/telnet logs/smtp

#   TIMESTAMP=$(date +%s)

#   echo "[+] Launching SSH Honeypot on port $RAND_SSH_PORT"
#   docker run -d --name deception_ssh -p $RAND_SSH_PORT:22 \
#     -v $(pwd)/logs/ssh:/log \
#     deception_ssh bash -c "tcpdump -i any port 22 -w /log/ssh_${TIMESTAMP}.pcap & /usr/sbin/sshd -D"

#   echo "[+] Launching HTTP Honeypot on port $RAND_HTTP_PORT"
#   docker run -d --name deception_http -p $RAND_HTTP_PORT:80 \
#     -v $(pwd)/logs/http:/log \
#     deception_http bash -c "tcpdump -i any port 80 -w /log/http_${TIMESTAMP}.pcap & apache2ctl -D FOREGROUND"

#   echo "[+] Launching FTP Honeypot on port $RAND_FTP_PORT"
#   docker run -d --name deception_ftp -p $RAND_FTP_PORT:21 \
#     -v $(pwd)/logs/ftp:/log \
#     deception_ftp bash -c "tcpdump -i any port 21 -w /log/ftp_${TIMESTAMP}.pcap & vsftpd"

#   echo "[+] Launching Telnet Honeypot on port $RAND_TELNET_PORT"
#   docker run -d --name deception_telnet -p $RAND_TELNET_PORT:23 \
#     -v $(pwd)/logs/telnet:/log \
#      deception_telnet bash -c "tcpdump -i any port 23 -w /log/telnet_${TIMESTAMP}.pcap & /usr/sbin/in.telnetd -debug -D report"

#   echo "[+] Launching SMTP Honeypot on port $RAND_SMTP_PORT"
#   docker run -d --name deception_smtp -p $RAND_SMTP_PORT:25 \
#     -v $(pwd)/logs/smtp:/log \
#     deception_smtp bash -c "tcpdump -i any port 25 -w /log/smtp_${TIMESTAMP}.pcap & postfix start-fg"

#   echo "[*] Ports Launched:"
#   echo "    SSH   -> $RAND_SSH_PORT"
#   echo "    HTTP  -> $RAND_HTTP_PORT"
#   echo "    FTP   -> $RAND_FTP_PORT"
#   echo "    Telnet-> $RAND_TELNET_PORT"
#   echo "    SMTP  -> $RAND_SMTP_PORT"

#   echo "[*] Sleeping for 5 minutes before restarting services..."
#   sleep 300
# done




#!/bin/bash

while true; do
  echo "[*] Cleaning up old containers..."
  for name in deception_ssh deception_http deception_ftp deception_telnet deception_smtp; do
    if docker ps -a --format '{{.Names}}' | grep -q "^$name$"; then
      echo "    [-] Removing existing container: $name"
      docker rm -f "$name" >/dev/null 2>&1
    fi
  done

  RAND_SSH_PORT=$((RANDOM%10000+10000))
  RAND_HTTP_PORT=$((RANDOM%10000+20000))
  RAND_FTP_PORT=$((RANDOM%10000+30000))
  RAND_TELNET_PORT=$((RANDOM%10000+40000))
  RAND_SMTP_PORT=$((RANDOM%10000+50000))

  mkdir -p logs/ssh logs/http logs/ftp logs/telnet logs/smtp

  TIMESTAMP=$(date +%s)

  echo "[+] Launching SSH Honeypot on port $RAND_SSH_PORT"
  docker run -d --name deception_ssh -p $RAND_SSH_PORT:22 \
    -v "$(pwd)/logs/ssh:/log" \
    deception_ssh bash -c "\
      echo 'Starting tcpdump for SSH'; \
      tcpdump -U -i any -n port 22 -w /log/ssh_${TIMESTAMP}.pcap 2>> /log/tcpdump_ssh.log & \
      echo 'Starting sshd'; \
      /usr/sbin/sshd -D"

  echo "[+] Launching HTTP Honeypot on port $RAND_HTTP_PORT"
  docker run -d --name deception_http -p $RAND_HTTP_PORT:80 \
    -v "$(pwd)/logs/http:/log" \
    deception_http bash -c "\
      echo 'Starting tcpdump for HTTP'; \
      tcpdump -U -i any -n tcp port 80 -w /log/http_${TIMESTAMP}.pcap 2>> /log/tcpdump_http.log & \
      echo 'Starting Apache'; \
      apache2ctl -D FOREGROUND"

  echo "[+] Launching FTP Honeypot on port $RAND_FTP_PORT"
  docker run -d --name deception_ftp -p $RAND_FTP_PORT:21 \
    -v "$(pwd)/logs/ftp:/log" \
    deception_ftp bash -c "\
      echo 'Starting tcpdump for FTP'; \
      tcpdump -U -i any -n port 21 -w /log/ftp_${TIMESTAMP}.pcap 2>> /log/tcpdump_ftp.log & \
      echo 'Starting vsftpd'; \
      vsftpd /etc/vsftpd.conf 2>&1 | tee /log/vsftpd.log & \
      tail -f /dev/null"

  echo "[+] Launching Telnet Honeypot on port $RAND_TELNET_PORT"
  docker run -d --name deception_telnet -p $RAND_TELNET_PORT:23 \
    -v "$(pwd)/logs/telnet:/log" \
    deception_telnet bash -c "\
      echo 'Starting tcpdump for Telnet'; \
      tcpdump -U -i any -n port 23 -w /log/telnet_${TIMESTAMP}.pcap 2>> /log/tcpdump_telnet.log & \
      echo 'Starting inetd'; \
      /usr/sbin/inetd -d 2>> /log/inetd.log & \
      tail -f /dev/null"

  echo "[+] Launching SMTP Honeypot on port $RAND_SMTP_PORT"
  docker run -d --name deception_smtp -p $RAND_SMTP_PORT:25 \
    -v "$(pwd)/logs/smtp:/log" \
    deception_smtp bash -c "\
      echo 'Starting tcpdump for SMTP'; \
      tcpdump -U -i any -n port 25 -w /log/smtp_${TIMESTAMP}.pcap 2>> /log/tcpdump_smtp.log & \
      echo 'Starting Postfix'; \
      postfix start-fg 2>> /log/postfix.log"

  echo "[*] Ports Launched:"
  echo "    SSH    -> $RAND_SSH_PORT"
  echo "    HTTP   -> $RAND_HTTP_PORT"
  echo "    FTP    -> $RAND_FTP_PORT"
  echo "    Telnet -> $RAND_TELNET_PORT"
  echo "    SMTP   -> $RAND_SMTP_PORT"

  echo "[*] Sleeping for 5 minutes before restarting services..."
  sleep 300
done
