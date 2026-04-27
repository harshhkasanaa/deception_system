FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    inetutils-inetd \
    telnetd \
    tcpdump \
    net-tools

# Create log directory
RUN mkdir -p /log

# Copy telnet service config
COPY telnetd.conf /etc/inetd.conf

EXPOSE 23

CMD ["/usr/sbin/inetutils-inetd", "-d"]