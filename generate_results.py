import os
from analyze_pcap import extract_summary_data

log_dirs = ["logs/ssh", "logs/http", "logs/ftp", "logs/smtp", "logs/telnet"]

for directory in log_dirs:
    if not os.path.exists(directory):
        print(f"[!] Directory missing: {directory}")
        continue

    for f in os.listdir(directory):
        if f.endswith(".pcap"):
            path = os.path.join(directory, f)
            extract_summary_data(path)
