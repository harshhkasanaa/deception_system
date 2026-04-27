FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    openssh-server \
    tcpdump \
    iproute2 \
    net-tools

# Create required runtime dirs
RUN mkdir /var/run/sshd

# Generate SSH host keys (IMPORTANT)
RUN ssh-keygen -A

# Fake honeypot user
RUN useradd -m admin && \
    echo "admin:admin123" | chpasswd

EXPOSE 22

CMD ["/usr/sbin/sshd", "-D"]