# FROM debian:stable-slim

# RUN apt-get update && \
#     apt-get install -y vsftpd tcpdump && \
#     mkdir -p /log /var/run/vsftpd/empty

# COPY vsftpd.conf /etc/vsftpd.conf

# EXPOSE 21

# CMD bash -c "\
#     tcpdump -U -i any port 21 -w /log/ftp_$(date +%s).pcap & \
#     vsftpd"

FROM debian:stable-slim

# Install required packages
RUN apt-get update && \
    apt-get install -y vsftpd tcpdump && \
    mkdir -p /log /var/run/vsftpd/empty /srv/ftp && \
    chown -R root:root /log /srv/ftp && \
    chmod -R 755 /log /srv/ftp
    # Add this to Dockerfile after creating /srv/ftp
RUN echo "Welcome to Decoy FTP Server" > /srv/ftp/README.txt
RUN chmod -R 755 /srv/ftp && chown -R ftp:ftp /srv/ftp


# Copy vsftpd configuration
COPY vsftpd.conf /etc/vsftpd.conf

# Start tcpdump and vsftpd, capture logs, and keep container running
CMD bash -c "\
  echo 'Starting tcpdump'; \
  tcpdump -U -i any -n port 21 -w /log/ftp_$(date +%s).pcap 2>> /log/tcpdump_ftp.log & \
  echo 'Starting vsftpd'; \
  vsftpd /etc/vsftpd.conf 2>&1 | tee /log/vsftpd.log & \
  tail -f /dev/null"
