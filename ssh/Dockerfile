# FROM ubuntu:20.04

# ENV DEBIAN_FRONTEND=noninteractive

# RUN apt update && \
#     apt install -y openssh-server tcpdump && \
#     echo 'root:toor' | chpasswd && \
#     mkdir -p /var/run/sshd /log && \
#     sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config && \
#     sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config && \
#     echo 'Banner /etc/issue.net' >> /etc/ssh/sshd_config && \
#     echo "Welcome to the Decoy SSH Server" > /etc/issue.net

# EXPOSE 22

# CMD bash -c "\
#     tcpdump -U -i any port 22 -w /log/ssh_$(date +%s).pcap & \
#     /usr/sbin/sshd -D"


FROM ubuntu:20.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && \
    apt-get install -y openssh-server tcpdump && \
    mkdir -p /log && \
    chown -R root:root /log && \
    chmod -R 755 /log && \
    echo 'root:toor' | chpasswd && \
    mkdir /var/run/sshd && \
    sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config && \
    sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config && \
    echo 'Banner /etc/issue.net' >> /etc/ssh/sshd_config && \
    echo "Welcome to the Decoy SSH Server" > /etc/issue.net

EXPOSE 22

CMD bash -c "tcpdump -U -i eth0 port 22 -w /log/ssh_$(date +%s).pcap 2>> /log/tcpdump_ssh.log & /usr/sbin/sshd -D"