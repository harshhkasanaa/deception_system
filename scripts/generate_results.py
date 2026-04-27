import os
import time

from scapy.all import rdpcap


# ==========================================
# PATH CONFIG
# ==========================================

BASE_DIR = os.path.abspath(
    os.path.dirname(__file__)
)

LOG_DIR = os.path.join(
    BASE_DIR,
    "logs"
)

REPORT_FILE = os.path.join(
    BASE_DIR,
    "reports.txt"
)

SUMMARY_FILE = os.path.join(
    BASE_DIR,
    "results_summary.csv"
)

PROCESSED_FILE = os.path.join(
    BASE_DIR,
    "processed_files.txt"
)


# ==========================================
# LOAD PROCESSED FILES
# ==========================================

def load_processed():

    if not os.path.exists(PROCESSED_FILE):
        return set()

    with open(PROCESSED_FILE, "r") as f:
        return set(
            line.strip()
            for line in f.readlines()
        )


# ==========================================
# SAVE PROCESSED FILE
# ==========================================

def save_processed(file):

    with open(PROCESSED_FILE, "a") as f:
        f.write(file + "\n")


# ==========================================
# SAFE PCAP ANALYSIS
# ==========================================

def analyze_pcap(file_path):

    try:

        if os.path.getsize(file_path) < 4096:

            print(
                f"[SKIP] Empty PCAP: {file_path}"
            )

            return None

        packets = rdpcap(file_path)

        if len(packets) == 0:

            print(
                f"[SKIP] No packets: {file_path}"
            )

            return None

        total_packets = len(packets)

        syn_count = 0
        rst_count = 0

        start_time = packets[0].time
        end_time = packets[-1].time

        duration = round(
            end_time - start_time,
            2
        )

        for pkt in packets:

            if pkt.haslayer("TCP"):

                flags = pkt["TCP"].flags

                if flags == "S":
                    syn_count += 1

                if flags == "R":
                    rst_count += 1

        return {

            "packets": total_packets,
            "syn": syn_count,
            "rst": rst_count,
            "duration": duration

        }

    except Exception as e:

        print(
            f"[ERROR] {file_path}: {e}"
        )

        return None


# ==========================================
# MAIN GENERATOR
# ==========================================

def generate():

    processed = load_processed()

    # Create summary file header

    if not os.path.exists(SUMMARY_FILE):

        with open(
            SUMMARY_FILE,
            "w"
        ) as f:

            f.write(
                "file,service,packets,syn,duration,rst\n"
            )

    for service in os.listdir(LOG_DIR):

        service_path = os.path.join(
            LOG_DIR,
            service
        )

        if not os.path.isdir(service_path):
            continue

        for file in os.listdir(service_path):

            if not file.endswith(".pcap"):
                continue

            full_path = os.path.join(
                service_path,
                file
            )

            if full_path in processed:
                continue

            print(
                f"[PROCESSING] {file}"
            )

            result = analyze_pcap(
                full_path
            )

            if result is None:

                save_processed(full_path)
                continue

            timestamp = time.ctime()

            # WRITE REPORT

            with open(
                REPORT_FILE,
                "a"
            ) as rep:

                rep.write(
                    f"\n{'='*60}\n"
                )

                rep.write(
                    f"File: {file}\n"
                )

                rep.write(
                    f"Time: {timestamp}\n"
                )

                rep.write(
                    f"Total Packets: {result['packets']}\n"
                )

                rep.write(
                    f"Duration: {result['duration']} sec\n"
                )

                rep.write(
                    f"SYN: {result['syn']}\n"
                )

                rep.write(
                    f"RST: {result['rst']}\n"
                )

            # WRITE SUMMARY CSV

            with open(
                SUMMARY_FILE,
                "a"
            ) as summ:

                summ.write(

                    f"{file},"
                    f"{service},"
                    f"{result['packets']},"
                    f"{result['syn']},"
                    f"{result['duration']},"
                    f"{result['rst']}\n"

                )

            save_processed(full_path)

    print("Results updated.")


# ==========================================

if __name__ == "__main__":

    generate()