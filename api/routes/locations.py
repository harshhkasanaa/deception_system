import os
from collections import defaultdict

from analyzer.analyze_pcap import extract_ips
from utils.geoip_lookup import get_location


PCAP_DIR = "pcap_logs"


def get_attack_locations():

    ip_data = defaultdict(lambda: {
        "connections": 0,
        "services": set()
    })

    for file in os.listdir(PCAP_DIR):

        if not file.endswith(".pcap"):
            continue

        service = file.split("_")[0]

        path = os.path.join(PCAP_DIR, file)

        ips = extract_ips(path)

        for ip in ips:

            ip_data[ip]["connections"] += 1
            ip_data[ip]["services"].add(service)

    results = []

    for ip, data in ip_data.items():

        loc = get_location(ip)

        if not loc:
            continue

        results.append({

            "ip": ip,
            "country": loc["country"],
            "city": loc["city"],
            "lat": loc["lat"],
            "lon": loc["lon"],
            "services": list(data["services"]),
            "connections": data["connections"]

        })

    return results