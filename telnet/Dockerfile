# # FROM ubuntu:22.04

# # ENV DEBIAN_FRONTEND=noninteractive

# # # Prevent service startup during installation
# # RUN echo '#!/bin/sh\nexit 101' > /usr/sbin/policy-rc.d && \
# #     chmod +x /usr/sbin/policy-rc.d

# # RUN apt-get update && \
# #     apt-get install -y telnetd tcpdump inetutils-inetd net-tools && \
# #     mkdir -p /log && \
# #     chmod 755 /log && \
# #     apt-get clean && \
# #     rm -rf /var/lib/apt/lists/* && \
# #     if [ -f /usr/sbin/in.telnetd ]; then echo 'Telnetd binary found'; else echo 'Telnetd missing'; exit 1; fi

# # COPY telnetd.conf /etc/inetd.conf

# # EXPOSE 23

# # CMD bash -c "\
# #     tcpdump -U -i any port 23 -w /log/telnet_$(date +%s).pcap & \
# #     /usr/sbin/inetd && \
# #     tail -f /dev/null"


# FROM ubuntu:22.04

# ENV DEBIAN_FRONTEND=noninteractive

# RUN echo '#!/bin/sh\nexit 101' > /usr/sbin/policy-rc.d && \
#     chmod +x /usr/sbin/policy-rc.d

# RUN apt-get update && \
#     apt-get install -y telnetd tcpdump inetutils-inetd net-tools && \
#     mkdir -p /log && \
#     chown -R root:root /log && \
#     chmod -R 755 /log && \
#     echo 'root:toor' | chpasswd && \
#     echo "pts/0" >> /etc/securetty && \
#     echo "pts/1" >> /etc/securetty && \
#     apt-get clean && \
#     rm -rf /var/lib/apt/lists/* && \
#     if [ -f /usr/sbin/in.telnetd ]; then echo "Telnetd binary found"; else echo "Telnetd binary missing"; exit 1; fi

# COPY telnetd.conf /etc/inetd.conf

# EXPOSE 23

# CMD bash -c "tcpdump -U -i eth0 -n port 23 -w /log/telnet_$(date +%s).pcap 2>> /log/tcpdump_telnet.log & /usr/sbin/inetd -d -R 100 2>> /log/inetd.log & tail -f /dev/null"


FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

# Prevent service startup during installation
RUN echo '#!/bin/sh\nexit 101' > /usr/sbin/policy-rc.d && \
    chmod +x /usr/sbin/policy-rc.d

RUN apt-get update && \
    apt-get install -y telnetd tcpdump inetutils-inetd net-tools && \
    mkdir -p /log && \
    chown -R root:root /log && \
    chmod -R 755 /log && \
    echo 'root:toor' | chpasswd && \
    echo "pts/0" >> /etc/securetty && \
    echo "pts/1" >> /etc/securetty && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/* && \
    if [ -f /usr/sbin/in.telnetd ]; then echo "Telnetd binary found"; else echo "Telnetd binary missing"; exit 1; fi

COPY telnetd.conf /etc/inetd.conf

EXPOSE 23

CMD bash -c "tcpdump -U -i any -n port 23 -w /log/telnet_$(date +%s).pcap 2>> /log/tcpdump_telnet.log & /usr/sbin/inetd -d -R 100 2>> /log/inetd.log"

