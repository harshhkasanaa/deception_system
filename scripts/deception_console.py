import time
import subprocess
import os
import sys
import tty
import termios
import select
import collections

from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.table import Table
from rich.live import Live
from rich.text import Text
from rich.align import Align
from rich.columns import Columns

from pyfiglet import figlet_format

from system_utils import (
    get_system_ip,
    get_cpu_usage,
    get_memory_usage
)

from container_utils import (
    start_honeypots,
    stop_honeypots,
    rotate_ports,
    get_running_containers
)

from pcap_utils import (
    get_pcap_count,
    get_service_pcap_counts
)

console = Console()

logs = []
start_time = time.time()

# ==========================================
# CACHE (Performance)
# ==========================================

last_container_update = 0
cached_container_panel = None

last_results_update = 0
cached_results_map = {}

# Rolling packet history for sparkline chart (last 30 ticks per service)
packet_history = collections.defaultdict(lambda: collections.deque([0] * 30, maxlen=30))
last_packet_snapshot = {}

# ==========================================
# LOG HANDLER
# ==========================================

def add_log(msg):
    timestamp = time.strftime("%H:%M:%S")
    logs.append(f"[{timestamp}] {msg}")
    if len(logs) > 40:
        logs.pop(0)

# ==========================================
# NON BLOCKING INPUT
# ==========================================

def read_key():
    if select.select([sys.stdin], [], [], 0)[0]:
        return sys.stdin.read(1)
    return None

# ==========================================
# HEADER
# ==========================================

def build_header():
    from pyfiglet import figlet_format
    from rich.text import Text
    from rich.panel import Panel
    from rich.align import Align

    # Use SHADOW font
    left_raw  = figlet_format("DECEPTION", font="slant").split("\n")
    right_raw = figlet_format("SYSTEM",    font="slant").split("\n")

    # Match heights
    height = max(len(left_raw), len(right_raw))
    left_raw  += [""] * (height - len(left_raw))
    right_raw += [""] * (height - len(right_raw))

    # Normalize widths
    lw = max(len(l) for l in left_raw)
    rw = max(len(r) for r in right_raw)

    left_raw  = [l.ljust(lw) for l in left_raw]
    right_raw = [r.ljust(rw) for r in right_raw]

    # Combine text
    lines = [l + "      " + r for l, r in zip(left_raw, right_raw)]

    art = Text(justify="center")

    for i, line in enumerate(lines):
        row = Text()

        for j, ch in enumerate(line):

            # Detect shadow layer
            shadow_char = (
                lines[i - 1][j - 1]
                if i > 0 and j > 0
                else " "
            )

            if ch != " ":
                # 🔴 Main header text
                row.append(ch, style="bold bright_red")

            elif shadow_char != " ":
                # ⚪ Shadow layer
                row.append(shadow_char, style="bold white")

            else:
                row.append(" ")

        art.append_text(row)
        art.append("\n")

    # Accent divider
    accent = Text(justify="center")
    accent.append("◆ ", style="bold bright_cyan")
    accent.append("━" * 80, style="bold bright_cyan")
    accent.append(" ◆", style="bold bright_cyan")

    combined = Text()
    combined.append_text(art)
    combined.append_text(accent)

    return Panel(
        Align.center(combined),
        border_style="bright_cyan",
        padding=(0, 2)
        # ✅ Background removed here
    )

# ==========================================
# SYSTEM PANEL
# ==========================================

def build_system():
    uptime = int(time.time() - start_time)

    table = Table.grid(padding=(0, 1))

    table.add_row("[cyan]System IP[/]",  get_system_ip())
    table.add_row("[green]CPU[/]",        f"{get_cpu_usage()} %")
    table.add_row("[magenta]Memory[/]",   f"{get_memory_usage()} %")
    table.add_row("[yellow]PCAP Files[/]", str(get_pcap_count()))

    results_count = 0
    if os.path.exists("results_summary.csv"):
        try:
            with open("results_summary.csv", "r") as f:
                results_count = len(f.readlines()) - 1
        except:
            pass

    table.add_row("[bold yellow]Results[/]", str(results_count))
    table.add_row("[white]Uptime[/]",        f"{uptime}s")

    return Panel(
        table,
        title="[bold cyan]System Status[/]",
        border_style="cyan"
    )

# ==========================================
# CONTAINERS PANEL — clean Rich Table
# ==========================================

_SERVICE_COLORS = {
    "deception_ssh":   "cyan",
    "deception_telnet":"green",
    "deception_smtp":  "yellow",
    "deception_http":  "blue",
    "deception_ftp":   "magenta",
}

def _color_for(name: str) -> str:
    for key, color in _SERVICE_COLORS.items():
        if key in name.lower():
            return color
    return "white"


def build_containers():
    global last_container_update, cached_container_panel

    if (
        time.time() - last_container_update > 2
        or cached_container_panel is None
    ):
        try:
            result = subprocess.run(
                [
                    "docker", "ps",
                    "--format",
                    "{{.ID}}\t{{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"
                ],
                capture_output=True, text=True, timeout=3
            )

            table = Table(
                show_header=True,
                header_style="bold green",
                border_style="bright_black",
                row_styles=["none", "dim"],
                expand=True,
            )
            table.add_column("ID",     style="dim white",   width=13, no_wrap=True)
            table.add_column("Name",   style="bold white",  min_width=16)
            table.add_column("Image",  style="cyan",        min_width=14)
            table.add_column("Status", style="green",       width=18, no_wrap=True)
            table.add_column("Ports",  style="yellow",      min_width=22)

            lines = result.stdout.strip().split("\n")
            for line in lines:
                if not line.strip():
                    continue
                parts = line.split("\t")
                # Pad to 5 fields
                while len(parts) < 5:
                    parts.append("-")

                cid, name, image, status, ports = parts[:5]

                # Shorten status — keep "Up 2 minutes" etc.
                if "Up" in status:
                    status_text = Text("● " + status.strip(), style="bold green")
                elif "Exited" in status:
                    status_text = Text("● " + status.strip(), style="bold red")
                else:
                    status_text = Text("● " + status.strip(), style="yellow")

                # Clean up ports: split on comma, one per line feel
                port_lines = [p.strip() for p in ports.split(",") if p.strip()]
                ports_text = Text("\n".join(port_lines) if port_lines else "-",
                                  style=_color_for(name))

                table.add_row(
                    cid[:12],
                    name.strip(),
                    image.strip(),
                    status_text,
                    ports_text,
                )

            if not lines or not any(l.strip() for l in lines):
                table.add_row("-", "[dim]No containers running[/]", "-", "-", "-")

            cached_container_panel = Panel(
                table,
                title="[bold green]Active Containers[/]",
                border_style="green"
            )

        except Exception as e:
            cached_container_panel = Panel(
                f"[red]Error fetching containers:[/] {e}",
                title="[bold green]Active Containers[/]",
                border_style="green"
            )

        last_container_update = time.time()

    return cached_container_panel

# ==========================================
# HTOP-STYLE LIVE PACKET CHART
# ==========================================

BAR_WIDTH   = 24
SPARK_CHARS = " ▁▂▃▄▅▆▇█"

_SVC_COLORS = {
    "ssh":    "cyan",
    "telnet": "green",
    "smtp":   "yellow",
    "http":   "blue",
    "ftp":    "magenta",
}


def _spark(history) -> Text:
    """Return a sparkline Text from a deque of int values."""
    vals = list(history)
    hi   = max(vals) if max(vals) > 0 else 1
    txt  = Text()
    for v in vals:
        idx = int((v / hi) * (len(SPARK_CHARS) - 1))
        txt.append(SPARK_CHARS[idx])
    return txt


def _bar(value: int, max_val: int, width: int = BAR_WIDTH) -> Text:
    """Return a filled block-bar Text."""
    filled   = int((value / max_val) * width) if max_val > 0 else 0
    empty    = width - filled
    # gradient: full blocks fade from bright to dim
    bar_str  = "█" * filled + "░" * empty
    pct      = (value / max_val * 100) if max_val > 0 else 0
    return Text(f"{bar_str} {pct:5.1f}%")


def build_live_chart(counts: dict, results_map: dict) -> Table:
    """
    htop-style bar chart + sparkline for packet activity per service.
    Updates the rolling history every call.
    """
    global packet_history, last_packet_snapshot

    # --- collect current packet counts ---
    current = {}
    for svc in counts:
        svc_lower = svc.lower()
        pkt = 0
        if svc_lower in results_map:
            try:
                pkt = int(results_map[svc_lower][0])
            except (ValueError, IndexError):
                pkt = 0
        current[svc_lower] = pkt

    # --- push delta into history ---
    for svc, pkt in current.items():
        prev  = last_packet_snapshot.get(svc, pkt)
        delta = max(0, pkt - prev)
        packet_history[svc].append(delta)

    last_packet_snapshot = dict(current)

    # --- build grid ---
    max_pkt = max(current.values()) if current else 1
    if max_pkt == 0:
        max_pkt = 1

    grid = Table.grid(padding=(0, 1))
    grid.add_column(width=7,  no_wrap=True)   # service label
    grid.add_column(width=BAR_WIDTH + 8)       # bar + pct
    grid.add_column(width=30, no_wrap=True)    # sparkline

    for svc in sorted(current.keys()):
        color   = _SVC_COLORS.get(svc, "white")
        pkt     = current[svc]
        bar     = _bar(pkt, max_pkt)
        bar.stylize(f"bold {color}")
        spark   = _spark(packet_history[svc])
        spark.stylize(f"dim {color}")

        grid.add_row(
            Text(svc.upper(), style=f"bold {color}"),
            bar,
            spark,
        )

    return grid

# ==========================================
# PCAP + RESULTS STATS  (table + live chart)
# ==========================================

def build_pcap():
    global last_results_update, cached_results_map

    counts = get_service_pcap_counts()

    # ---- Stats table ----
    table = Table(
        show_header=True,
        header_style="bold magenta",
        border_style="bright_black",
        expand=True,
    )
    table.add_column("Service", style="bold magenta")
    table.add_column("Files",   style="cyan",   justify="right")
    table.add_column("Packets", style="green",  justify="right")
    table.add_column("SYN",     style="yellow", justify="right")
    table.add_column("RST",     style="red",    justify="right")

    BASE_DIR     = os.path.abspath(os.path.dirname(__file__))
    summary_file = os.path.join(BASE_DIR, "results_summary.csv")

    if (
        os.path.exists(summary_file)
        and (time.time() - last_results_update > 2)
    ):
        cached_results_map = {}
        try:
            with open(summary_file, "r") as f:
                lines = f.readlines()[1:]
                for line in lines:
                    parts = line.strip().split(",")
                    if len(parts) >= 6:
                        service = parts[1].lower()
                        cached_results_map[service] = (
                            parts[2], parts[3], parts[5]
                        )
        except:
            pass
        last_results_update = time.time()

    for svc, count in counts.items():
        svc_lower = svc.lower()
        packets, syn, rst = "-", "-", "-"
        if svc_lower in cached_results_map:
            packets, syn, rst = cached_results_map[svc_lower]
        table.add_row(svc.upper(), str(count), packets, syn, rst)

    # ---- Live packet chart ----
    chart_grid = build_live_chart(counts, cached_results_map)

    # ---- Divider ----
    divider = Text("─" * 42, style="dim bright_black")

    # ---- Combine with a wrapper grid ----
    wrapper = Table.grid()
    wrapper.add_row(table)
    wrapper.add_row(divider)
    wrapper.add_row(
        Text(" PKT/s Activity", style="bold dim magenta")
    )
    wrapper.add_row(chart_grid)

    return Panel(
        wrapper,
        title="[bold magenta]PCAP + Result Stats[/]",
        border_style="magenta"
    )

# ==========================================
# OUTPUT PANEL
# ==========================================

def build_output():
    text = "\n".join(logs)
    if not text:
        text = "No commands executed yet"
    return Panel(
        text,
        title="[bold white]Command Output[/]",
        border_style="white"
    )

# ==========================================
# INPUT PANEL
# ==========================================

def build_input(buffer):
    help_text = Text()
    help_text.append(
        "[1] Start  [2] Stop  [3] Rotate  [4] Ports  [5] Generate  [0] Exit\n\n",
        style="bold cyan"
    )
    help_text.append("> ", style="bold yellow")
    help_text.append(buffer, style="bold white")
    help_text.append("█", style="bold white")

    return Panel(
        help_text,
        title="[bold cyan]Command Input[/]",
        border_style="cyan"
    )

# ==========================================
# LAYOUT
# ==========================================

def create_layout():
    layout = Layout()
    layout.split_column(
        Layout(name="header", size=8),
        Layout(name="body")
    )
    layout["body"].split_row(
        Layout(name="left"),
        Layout(name="center"),
        Layout(name="right")
    )
    layout["left"].split_column(
        Layout(name="system", size=8),
        Layout(name="pcap")
    )
    layout["right"].split_column(
        Layout(name="output"),
        Layout(name="input", size=8)
    )
    return layout

# ==========================================
# GET DOCKER PORT MAPPINGS
# ==========================================

def get_docker_ports() -> list[str]:
    """Return a list of formatted port-mapping strings from running containers."""
    try:
        result = subprocess.run(
            [
                "docker", "ps",
                "--format",
                "{{.Names}}\t{{.Ports}}"
            ],
            capture_output=True, text=True, timeout=3
        )
        lines = []
        for line in result.stdout.strip().split("\n"):
            if not line.strip():
                continue
            parts = line.split("\t", 1)
            name  = parts[0].strip() if parts else "?"
            ports = parts[1].strip() if len(parts) > 1 else "(none)"
            # Split multi-port entries; skip IPv6 [::] duplicates
            for mapping in ports.split(","):
                mapping = mapping.strip()
                if mapping and not mapping.startswith("[::]"):
                    lines.append(f"  {name:<22} {mapping}")
        return lines if lines else ["  No active port mappings found"]
    except Exception as e:
        return [f"  Error: {e}"]

# ==========================================
# COMMAND EXECUTION
# ==========================================

def execute_command(choice):
    if choice == "1":
        start_honeypots()
        add_log("Started Honeypots")

    elif choice == "2":
        stop_honeypots()
        add_log("Stopped Honeypots")

    elif choice == "3":
        rotate_ports()
        add_log("Rotated Ports")

    elif choice == "4":
        add_log("=== Active Docker Port Mappings ===")
        for line in get_docker_ports():
            add_log(line)

    elif choice == "5":
        subprocess.run(["python", "generate_results.py"])
        add_log("Results Generated")

    elif choice == "0":
        add_log("Exiting...")
        raise KeyboardInterrupt

    else:
        add_log(f"Invalid command: {choice}")

# ==========================================
# MAIN LOOP
# ==========================================

def main():
    layout     = create_layout()
    input_buffer = ""

    fd           = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)

    try:
        tty.setcbreak(fd)

        with Live(layout, refresh_per_second=15, screen=True):

            while True:
                key = read_key()

                if key:
                    if key in ("\n", "\r"):
                        execute_command(input_buffer)
                        input_buffer = ""
                    elif key in ("\x7f", "\x08"):
                        input_buffer = input_buffer[:-1]
                    elif key == "\x03":
                        raise KeyboardInterrupt
                    elif key.isprintable():
                        input_buffer += key

                layout["header"].update(build_header())
                layout["system"].update(build_system())
                layout["center"].update(build_containers())
                layout["pcap"].update(build_pcap())
                layout["output"].update(build_output())
                layout["input"].update(build_input(input_buffer))

                time.sleep(0.05)

    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("[bold red]Exiting...[/]")