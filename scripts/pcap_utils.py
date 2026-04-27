# File: scripts/pcap_utils.py

import os

# ==========================================
# Correct Logs Path
# ==========================================

BASE_DIR = os.path.abspath(
    os.path.dirname(__file__)
)

LOG_DIR = os.path.join(
    BASE_DIR,
    "logs"
)

# ==========================================
# Total PCAP Count
# ==========================================

def get_pcap_count():

    total = 0

    if not os.path.exists(LOG_DIR):
        return 0

    for service in os.listdir(LOG_DIR):

        service_path = os.path.join(
            LOG_DIR,
            service
        )

        if os.path.isdir(service_path):

            files = [

                f for f in os.listdir(
                    service_path
                )

                if f.endswith(".pcap")

            ]

            total += len(files)

    return total


# ==========================================
# PCAP Count Per Service
# ==========================================

def get_service_pcap_counts():

    counts = {}

    if not os.path.exists(LOG_DIR):
        return counts

    for service in os.listdir(LOG_DIR):

        service_path = os.path.join(
            LOG_DIR,
            service
        )

        if os.path.isdir(service_path):

            files = [

                f for f in os.listdir(
                    service_path
                )

                if f.endswith(".pcap")

            ]

            counts[service] = len(files)

    return counts


# ==========================================
# Get All PCAP Files
# ==========================================

def get_all_pcaps():

    pcaps = []

    if not os.path.exists(LOG_DIR):
        return pcaps

    for service in os.listdir(LOG_DIR):

        service_path = os.path.join(
            LOG_DIR,
            service
        )

        if os.path.isdir(service_path):

            for file in os.listdir(
                service_path
            ):

                if file.endswith(".pcap"):

                    pcaps.append(

                        os.path.join(
                            service_path,
                            file
                        )

                    )

    return pcaps