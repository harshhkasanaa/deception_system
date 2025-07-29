# FROM ubuntu:20.04

# ENV DEBIAN_FRONTEND=noninteractive

# RUN apt-get update && \
#     apt-get install -y apache2 tcpdump && \
#     mkdir -p /log && \
#     chown -R root:root /log && \
#     chmod -R 755 /log && \
#     apt-get clean && \
#     rm -rf /var/lib/apt/lists/*

# COPY index.html /var/www/html/index.html

# # Start tcpdump with broader capture and run Apache
# CMD bash -c "echo 'Starting tcpdump' && tcpdump -U -i any -n tcp -w /log/http_$(date +%s).pcap 2>> /log/tcpdump_http.log & echo 'Starting Apache' && apache2ctl -D FOREGROUND"


FROM ubuntu:20.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && \
    apt-get install -y apache2 tcpdump && \
    mkdir -p /log && \
    chown -R root:root /log && \
    chmod -R 755 /log && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

COPY index.html /var/www/html/index.html

# Start tcpdump with broader capture and run Apache
CMD bash -c "\
  echo 'Starting tcpdump'; \
  tcpdump -U -i any -n tcp port 80 -w /log/http_$(date +%s).pcap 2>> /log/tcpdump_http.log & \
  echo 'Starting Apache'; \
  apache2ctl -D FOREGROUND"
