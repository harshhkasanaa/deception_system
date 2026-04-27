FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    vsftpd \
    tcpdump \
    net-tools

# Required directories
RUN mkdir -p /var/run/vsftpd/empty \
    && mkdir -p /home/ftpuser/files

# Create FTP user
RUN useradd -m ftpuser \
    && echo "ftpuser:ftp123" | chpasswd

# Create readable content
RUN echo "Honeypot FTP Server" > /home/ftpuser/welcome.txt

# Fix permissions
RUN chmod -R 755 /home/ftpuser

COPY vsftpd.conf /etc/vsftpd.conf

EXPOSE 21

CMD ["vsftpd","/etc/vsftpd.conf"]