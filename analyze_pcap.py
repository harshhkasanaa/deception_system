# import argparse
# import os
# import time
# from scapy.all import rdpcap, TCP, IP
# from collections import Counter, defaultdict
# import matplotlib.pyplot as plt
# import csv

# def analyze_pcap(file_path, output_file=None, plot=False, for_web=False):
#     try:
#         packets = rdpcap(file_path)
#     except Exception as e:
#         error_msg = f"[!] Failed to read {file_path}: {e}"
#         return ([], error_msg) if for_web else None

#     total_packets = len(packets)
#     if total_packets == 0:
#         warning = f"[!] No packets found in {file_path}"
#         return ([], warning) if for_web else None

#     output_lines = []
#     output_lines.append(f"[+] Analyzing: {file_path}")
#     output_lines.append(f"Total packets: {total_packets}")

#     sizes = [len(pkt) for pkt in packets]
#     times = [float(pkt.time) for pkt in packets]
#     duration = max(times) - min(times)

#     output_lines.append(f"Packet size: min={min(sizes)}, max={max(sizes)}, avg={sum(sizes)//len(sizes)} bytes")
#     output_lines.append(f"Capture duration: {duration:.2f} seconds")
#     output_lines.append(f"Start time: {time.ctime(min(times))}")
#     output_lines.append(f"End time: {time.ctime(max(times))}\n")

#     proto_counter = Counter()
#     src_ips = Counter()
#     dst_ips = Counter()
#     src_ports = Counter()
#     dst_ports = Counter()

#     syn_count = 0
#     rst_count = 0
#     ssh_scanners = set()

#     time_buckets = defaultdict(int)
#     start_time = min(times)

#     parsed_packets = []  # ✅ For web table view
#     pkt_index = 1

#     for pkt in packets:
#         if pkt.haslayer(IP):
#             ip_layer = pkt[IP]
#             proto = pkt.lastlayer().name
#             proto_counter[proto] += 1
#             src_ips[ip_layer.src] += 1
#             dst_ips[ip_layer.dst] += 1

#             info = proto
#             sport = dport = "-"
#             if TCP in pkt:
#                 sport = pkt[TCP].sport
#                 dport = pkt[TCP].dport
#                 src_ports[sport] += 1
#                 dst_ports[dport] += 1

#                 flags = pkt[TCP].flags

#                 if flags == "S":
#                     syn_count += 1
#                     if dport == 22 and len(pkt) < 80:
#                         ssh_scanners.add(ip_layer.src)
#                 elif flags == "R":
#                     rst_count += 1
#                 info = f"Flags: {flags}"

#             parsed_packets.append({
#                 "No": pkt_index,
#                 "Time": f"{float(pkt.time - start_time):.6f}",
#                 "Source": ip_layer.src,
#                 "Destination": ip_layer.dst,
#                 "Protocol": proto,
#                 "Length": len(pkt),
#                 "Info": info
#             })
#             pkt_index += 1

#         # Time bucket (per 10 sec)
#         bucket = int((float(pkt.time) - start_time) // 10)
#         time_buckets[bucket] += 1

#     # Summary Sections
#     output_lines.append("--- Protocol Summary ---")
#     for proto, count in proto_counter.items():
#         output_lines.append(f"{proto}: {count}")
#     output_lines.append("")

#     def top_entries(title, counter):
#         output_lines.append(f"--- Top {title} ---")
#         for k, v in counter.most_common(5):
#             output_lines.append(f"{k}: {v} packets")
#         output_lines.append("")

#     top_entries("Source IPs", src_ips)
#     top_entries("Destination IPs", dst_ips)
#     top_entries("Source Ports", src_ports)
#     top_entries("Destination Ports", dst_ports)

#     output_lines.append("--- SSH Session Indicators ---")
#     output_lines.append(f"SYN packets (connection attempts): {syn_count}")
#     output_lines.append(f"RST packets (failed/rejected connections): {rst_count}")
#     output_lines.append("")

#     output_lines.append("--- Possible Scanning IPs Detected (SSH, Port 22 + SYN + <80 bytes) ---")
#     output_lines.extend(ssh_scanners if ssh_scanners else ["None Detected."])
#     output_lines.append("")

#     if output_file:
#         with open(output_file, "a") as f:
#             f.write(f"\n{'='*60}\n")
#             f.write(f"🗂️ File: {os.path.basename(file_path)} | Analyzed at: {time.ctime()}\n")
#             f.write(f"{'='*60}\n")
#             f.write("\n".join(output_lines) + "\n\n")
#         print(f"[+] Report written to {output_file}")

#     if plot:
#         buckets = sorted(time_buckets.keys())
#         counts = [time_buckets[b] for b in buckets]
#         plt.plot([b * 10 for b in buckets], counts)
#         plt.xlabel("Time (s)")
#         plt.ylabel("Packet Count")
#         plt.title(f"Traffic Over Time - {os.path.basename(file_path)}")
#         plt.grid()
#         plt.show()

#     return (parsed_packets, None) if for_web else None


# # ✅ Separated out for Flask web calls
# def analyze_single_pcap_for_web(file_path):
#     return analyze_pcap(file_path, for_web=True)


# # ==========================
# # 📁 MAIN: CLI Batch Runner
# # ==========================
# if __name__ == "__main__":
#     parser = argparse.ArgumentParser(description="Analyze all PCAP files in a folder.")
#     parser.add_argument("folder", help="Folder containing .pcap files (e.g., logs/ssh/)")
#     parser.add_argument("--output", help="Output report file name (e.g., report.txt)")
#     parser.add_argument("--plot", action="store_true", help="Show traffic time-series plot")
#     args = parser.parse_args()

#     if not os.path.isdir(args.folder):
#         print(f"[!] Folder not found: {args.folder}")
#         exit(1)

#     pcap_files = [f for f in os.listdir(args.folder) if f.endswith(".pcap")]
#     if not pcap_files:
#         print("[!] No .pcap files found.")
#         exit(1)

#     for f in sorted(pcap_files):
#         full_path = os.path.join(args.folder, f)
#         analyze_pcap(full_path, output_file=args.output, plot=args.plot)

# def extract_summary_data(pcap_path, output_csv="results_summary.csv"):
#     parsed, warning = analyze_pcap(pcap_path, for_web=True)
#     if warning:
#         print(f"[!] Skipping {pcap_path}: {warning}")
#         return

#     total_packets = len(parsed)
#     service = "unknown"
#     if "ssh" in pcap_path:
#         service = "SSH"
#     elif "http" in pcap_path:
#         service = "HTTP"
#     elif "ftp" in pcap_path:
#         service = "FTP"

#     syn_count = sum(1 for p in parsed if "Flags: S" in p["Info"])
#     avg_pkt_size = sum(int(p["Length"]) for p in parsed) // total_packets
#     duration = float(parsed[-1]["Time"]) - float(parsed[0]["Time"])

#     row = [os.path.basename(pcap_path), service, total_packets, syn_count, avg_pkt_size, round(duration, 2)]

#     # Append row to CSV
#     header = ["PCAP", "Service", "TotalPackets", "SYN_Count", "AvgPacketSize", "CaptureDuration"]
#     write_header = not os.path.exists(output_csv)

#     with open(output_csv, "a", newline="") as f:
#         writer = csv.writer(f)
#         if write_header:
#             writer.writerow(header)
#         writer.writerow(row)

#     print(f"[+] Added summary for {pcap_path}")



import argparse
import os
import time
from scapy.all import rdpcap, TCP, IP, UDP
from collections import Counter, defaultdict
import matplotlib.pyplot as plt
import csv

def analyze_pcap(file_path, output_file=None, plot=False, for_web=False):
    try:
        packets = rdpcap(file_path)
    except Exception as e:
        error_msg = f"[!] Failed to read {file_path}: {e}"
        return ([], error_msg) if for_web else None

    total_packets = len(packets)
    if total_packets == 0:
        warning = f"[!] No packets found in {file_path}"
        return ([], warning) if for_web else None

    sizes = [len(pkt) for pkt in packets]
    times = [float(pkt.time) for pkt in packets]
    duration = max(times) - min(times)

    proto_counter, src_ips, dst_ips = Counter(), Counter(), Counter()
    src_ports, dst_ports = Counter(), Counter()
    syn_count, rst_count, ack_count, udp_count, malformed_count = 0, 0, 0, 0, 0
    ssh_scanners, time_buckets = set(), defaultdict(int)
    start_time = min(times)

    parsed_packets = []
    pkt_index = 1

    for pkt in packets:
        if pkt.haslayer(IP):
            ip_layer = pkt[IP]
            proto = pkt.lastlayer().name
            proto_counter[proto] += 1
            src_ips[ip_layer.src] += 1
            dst_ips[ip_layer.dst] += 1

            info = proto
            sport = dport = "-"
            if TCP in pkt:
                sport = pkt[TCP].sport
                dport = pkt[TCP].dport
                src_ports[sport] += 1
                dst_ports[dport] += 1
                flags = pkt[TCP].flags

                if flags == "S":
                    syn_count += 1
                    if dport == 22 and len(pkt) < 80:
                        ssh_scanners.add(ip_layer.src)
                elif flags == "R":
                    rst_count += 1
                elif flags == "A":
                    ack_count += 1
                info = f"Flags: {flags}"
            elif UDP in pkt:
                udp_count += 1
                sport = pkt[UDP].sport
                dport = pkt[UDP].dport
                src_ports[sport] += 1
                dst_ports[dport] += 1
                info = "UDP"

            parsed_packets.append({
                "No": pkt_index,
                "Time": f"{float(pkt.time - start_time):.6f}",
                "Source": ip_layer.src,
                "Destination": ip_layer.dst,
                "Protocol": proto,
                "Length": len(pkt),
                "Info": info
            })
            pkt_index += 1
        else:
            malformed_count += 1

        bucket = int((float(pkt.time) - start_time) // 10)
        time_buckets[bucket] += 1

    output_lines = [
        f"[+] Analyzing: {file_path}",
        f"Total packets: {total_packets}",
        f"Packet size: min={min(sizes)}, max={max(sizes)}, avg={sum(sizes)//len(sizes)} bytes",
        f"Capture duration: {duration:.2f} seconds",
        f"Start time: {time.ctime(min(times))}",
        f"End time: {time.ctime(max(times))}\n",
        "--- Protocol Summary ---"
    ]
    for proto, count in proto_counter.items():
        output_lines.append(f"{proto}: {count}")
    output_lines.append("")

    def top_entries(title, counter):
        output_lines.append(f"--- Top {title} ---")
        for k, v in counter.most_common(5):
            output_lines.append(f"{k}: {v} packets")
        output_lines.append("")

    top_entries("Source IPs", src_ips)
    top_entries("Destination IPs", dst_ips)
    top_entries("Source Ports", src_ports)
    top_entries("Destination Ports", dst_ports)

    output_lines += [
        "--- TCP Flags Summary ---",
        f"SYN packets: {syn_count}",
        f"ACK packets: {ack_count}",
        f"RST packets: {rst_count}",
        f"UDP packets: {udp_count}",
        f"Malformed packets: {malformed_count}\n",
        "--- Possible SSH Scanning IPs ---"
    ]
    output_lines += ssh_scanners if ssh_scanners else ["None Detected."]
    output_lines.append("")

    if output_file:
        with open(output_file, "a") as f:
            f.write(f"\n{'='*60}\n")
            f.write(f"🗂️ File: {os.path.basename(file_path)} | Analyzed at: {time.ctime()}\n")
            f.write(f"{'='*60}\n")
            f.write("\n".join(output_lines) + "\n\n")
        print(f"[+] Report written to {output_file}")

    if plot:
        buckets = sorted(time_buckets.keys())
        counts = [time_buckets[b] for b in buckets]
        plt.plot([b * 10 for b in buckets], counts)
        plt.xlabel("Time (s)")
        plt.ylabel("Packet Count")
        plt.title(f"Traffic Over Time - {os.path.basename(file_path)}")
        plt.grid()
        plt.show()

    return (parsed_packets, None) if for_web else None


def analyze_single_pcap_for_web(file_path):
    return analyze_pcap(file_path, for_web=True)


def extract_summary_data(pcap_path, output_csv="results_summary.csv"):
    parsed, warning = analyze_pcap(pcap_path, for_web=True)
    if warning:
        print(f"[!] Skipping {pcap_path}: {warning}")
        return

    total_packets = len(parsed)
    service = "unknown"
    if "ssh" in pcap_path:
        service = "SSH"
    elif "http" in pcap_path:
        service = "HTTP"
    elif "ftp" in pcap_path:
        service = "FTP"

    syn_count = sum(1 for p in parsed if "Flags: S" in p["Info"])
    ack_count = sum(1 for p in parsed if "Flags: A" in p["Info"])
    rst_count = sum(1 for p in parsed if "Flags: R" in p["Info"])
    avg_pkt_size = sum(int(p["Length"]) for p in parsed) // total_packets
    duration = float(parsed[-1]["Time"]) - float(parsed[0]["Time"])

    row = [
        os.path.basename(pcap_path), service, total_packets,
        syn_count, ack_count, rst_count, avg_pkt_size, round(duration, 2)
    ]

    header = [
        "PCAP", "Service", "TotalPackets",
        "SYN_Count", "ACK_Count", "RST_Count",
        "AvgPacketSize", "CaptureDuration"
    ]

    write_header = not os.path.exists(output_csv)
    with open(output_csv, "a", newline="") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(header)
        writer.writerow(row)

    print(f"[+] Added summary for {pcap_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Analyze all PCAP files in logs subfolders.")
    parser.add_argument("log_folder", help="Top level logs folder containing protocol subfolders (e.g., logs/)")
    parser.add_argument("--output", help="Output report file name (e.g., report.txt)")
    parser.add_argument("--plot", action="store_true", help="Show traffic time-series plot per file")
    args = parser.parse_args()

    if not os.path.isdir(args.log_folder):
        print(f"[!] Folder not found: {args.log_folder}")
        exit(1)

    # Walk through all subdirectories in logs folder
    for root, dirs, files in os.walk(args.log_folder):
        pcap_files = [f for f in files if f.endswith(".pcap")]
        if not pcap_files:
            continue

        print(f"[+] Found {len(pcap_files)} .pcap files in {root}")
        for f in sorted(pcap_files):
            full_path = os.path.join(root, f)
            analyze_pcap(full_path, output_file=args.output, plot=args.plot)
