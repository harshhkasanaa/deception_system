# api/stats.py

import os
from api.config import LOG_BASE, SERVICES


def get_pcap_stats():

    stats = {}

    for service in SERVICES:

        service_path = os.path.join(LOG_BASE, service)

        if not os.path.exists(service_path):
            stats[service] = 0
            continue

        files = [
            f for f in os.listdir(service_path)
            if f.endswith(".pcap")
        ]

        stats[service] = len(files)

    return stats