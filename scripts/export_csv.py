import os
import csv
from scapy.all import rdpcap, TCP, IP

LOG_DIR = "logs"

rows = []

services = ["ssh", "http", "ftp", "telnet", "smtp"]

for service in services:

    path = f"{LOG_DIR}/{service}"

    if not os.path.exists(path):
        continue

    for file in os.listdir(path):

        if not file.endswith(".pcap"):
            continue

        pcap_path = os.path.join(path, file)

        if os.path.getsize(pcap_path) < 100:
            continue

        packets = rdpcap(pcap_path)

        for pkt in packets:

            if IP in pkt:

                proto = "OTHER"

                if TCP in pkt:
                    proto = "TCP"

                rows.append([
                    service,
                    pkt[IP].src,
                    pkt[IP].dst,
                    proto,
                    len(pkt)
                ])

with open("dataset.csv", "w", newline="") as f:

    writer = csv.writer(f)

    writer.writerow([
        "service",
        "src_ip",
        "dst_ip",
        "protocol",
        "packet_size"
    ])

    writer.writerows(rows)

print("[+] CSV dataset generated.")