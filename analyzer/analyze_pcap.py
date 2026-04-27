import os
import time
from collections import Counter

from scapy.all import rdpcap, TCP, IP, UDP


def analyze_pcap(file_path, output_file=None):

    try:
        packets = rdpcap(file_path)

    except Exception as e:
        return f"[!] Failed to read {file_path}: {e}"

    if len(packets) == 0:
        return f"[!] Empty capture: {file_path}"

    sizes = [len(pkt) for pkt in packets]
    times = [float(pkt.time) for pkt in packets]

    duration = max(times) - min(times)

    proto_counter = Counter()
    src_ips = Counter()
    dst_ips = Counter()

    syn_count = 0
    ack_count = 0
    rst_count = 0
    udp_count = 0

    ssh_scanners = set()

    for pkt in packets:

        if pkt.haslayer(IP):

            ip_layer = pkt[IP]

            proto_counter[pkt.lastlayer().name] += 1

            src_ips[ip_layer.src] += 1
            dst_ips[ip_layer.dst] += 1

            if TCP in pkt:

                flags = str(pkt[TCP].flags)

                if "S" in flags:

                    syn_count += 1

                    if pkt[TCP].dport == 22:
                        ssh_scanners.add(ip_layer.src)

                if "A" in flags:
                    ack_count += 1

                if "R" in flags:
                    rst_count += 1

            elif UDP in pkt:
                udp_count += 1

    # Build result string
    result = []

    result.append("=" * 60)
    result.append(f"File: {os.path.basename(file_path)}")
    result.append(f"Time: {time.ctime()}")
    result.append("=" * 60)

    result.append(f"Total Packets: {len(packets)}")
    result.append(f"Duration: {duration:.2f} sec")

    result.append("\nProtocol Summary:")

    for proto, count in proto_counter.items():
        result.append(f"{proto}: {count}")

    result.append("\nTCP Flags:")

    result.append(f"SYN: {syn_count}")
    result.append(f"ACK: {ack_count}")
    result.append(f"RST: {rst_count}")
    result.append(f"UDP: {udp_count}")

    result.append("\nPossible SSH Scanners:")

    for ip in ssh_scanners:
        result.append(ip)

    result_text = "\n".join(result)

    # Write if output file given
    if output_file:

        with open(output_file, "a") as f:
            f.write(result_text)
            f.write("\n\n")

    return result_text