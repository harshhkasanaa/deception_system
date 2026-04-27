# import time
# import subprocess
# import os
# import sys
# import tty
# import termios
# import select

# from rich.console import Console
# from rich.layout import Layout
# from rich.panel import Panel
# from rich.table import Table
# from rich.live import Live
# from rich.text import Text
# from rich.align import Align

# from pyfiglet import figlet_format

# from system_utils import (
#     get_system_ip,
#     get_cpu_usage,
#     get_memory_usage
# )

# from container_utils import (
#     start_honeypots,
#     stop_honeypots,
#     rotate_ports,
#     get_running_containers
# )

# from pcap_utils import (
#     get_pcap_count,
#     get_service_pcap_counts
# )

# console = Console()

# logs = []
# start_time = time.time()


# # ==========================================
# # LOG HANDLER
# # ==========================================

# def add_log(msg):

#     timestamp = time.strftime("%H:%M:%S")

#     logs.append(
#         f"[{timestamp}] {msg}"
#     )

#     if len(logs) > 40:
#         logs.pop(0)


# # ==========================================
# # NON-BLOCKING KEY READ
# # ==========================================

# def read_key():
#     """
#     Returns a single character from stdin if one is available,
#     otherwise returns None. Works because we set cbreak mode
#     before entering the Live loop — no getchlib needed.
#     """
#     if select.select([sys.stdin], [], [], 0)[0]:
#         return sys.stdin.read(1)
#     return None


# # ==========================================
# # HEADER
# # ==========================================

# def build_header():

#     title = figlet_format(
#         "DECEPTION",
#         font="slant"
#     )

#     return Panel(
#         Align.center(
#             Text(title, style="bold cyan")
#         ),
#         border_style="cyan"
#     )


# # ==========================================
# # SYSTEM PANEL
# # ==========================================

# def build_system():

#     uptime = int(
#         time.time() - start_time
#     )

#     table = Table.grid()

#     table.add_row(
#         "[cyan]System IP[/]",
#         get_system_ip()
#     )

#     table.add_row(
#         "[green]CPU[/]",
#         f"{get_cpu_usage()} %"
#     )

#     table.add_row(
#         "[magenta]Memory[/]",
#         f"{get_memory_usage()} %"
#     )

#     table.add_row(
#         "[yellow]PCAP Files[/]",
#         str(get_pcap_count())
#     )

#     table.add_row(
#         "[white]Uptime[/]",
#         f"{uptime}s"
#     )

#     return Panel(
#         table,
#         title="[bold cyan]System Status[/]",
#         border_style="cyan"
#     )


# # ==========================================
# # CONTAINERS PANEL
# # ==========================================

# def build_containers():

#     data = get_running_containers()

#     return Panel(
#         data,
#         title="[bold green]Active Containers[/]",
#         border_style="green"
#     )


# # ==========================================
# # PCAP STATS
# # ==========================================

# def build_pcap():

#     counts = get_service_pcap_counts()

#     table = Table()

#     table.add_column("Service")
#     table.add_column("Files")

#     for svc, count in counts.items():

#         table.add_row(
#             svc.upper(),
#             str(count)
#         )

#     return Panel(
#         table,
#         title="[bold magenta]PCAP Stats[/]",
#         border_style="magenta"
#     )


# # ==========================================
# # OUTPUT PANEL
# # ==========================================

# def build_output():

#     text = "\n".join(logs)

#     if not text:
#         text = "No commands executed yet"

#     return Panel(
#         text,
#         title="[bold white]Command Output[/]",
#         border_style="white"
#     )


# # ==========================================
# # INPUT PANEL
# # ==========================================

# def build_input(buffer):

#     help_text = Text()

#     help_text.append(
#         "[1] Start  "
#         "[2] Stop  "
#         "[3] Rotate  "
#         "[4] Show  "
#         "[5] Generate  "
#         "[0] Exit\n\n",
#         style="bold cyan"
#     )

#     help_text.append(
#         "> ",
#         style="bold yellow"
#     )

#     help_text.append(
#         buffer,
#         style="bold white"
#     )

#     help_text.append(
#         "█",
#         style="bold white"
#     )

#     return Panel(
#         help_text,
#         title="[bold cyan]Command Input[/]",
#         border_style="cyan"
#     )


# # ==========================================
# # LAYOUT
# # ==========================================

# def create_layout():

#     layout = Layout()

#     layout.split_column(

#         Layout(name="header", size=8),

#         Layout(name="body")

#     )

#     layout["body"].split_row(

#         Layout(name="left"),

#         Layout(name="center"),

#         Layout(name="right")

#     )

#     layout["left"].split_column(

#         Layout(name="system", size=8),

#         Layout(name="pcap")

#     )

#     layout["center"].update(
#         build_containers()
#     )

#     layout["right"].split_column(

#         Layout(name="output"),

#         Layout(name="input", size=8)

#     )

#     return layout


# # ==========================================
# # COMMAND EXECUTOR
# # ==========================================

# def execute_command(choice):

#     if choice == "1":

#         start_honeypots()
#         add_log("Started Honeypots")

#     elif choice == "2":

#         stop_honeypots()
#         add_log("Stopped Honeypots")

#     elif choice == "3":

#         rotate_ports()
#         add_log("Rotated Ports")

#     elif choice == "4":

#         data = get_running_containers()
#         add_log("Containers Listed")
#         add_log(data)

#     elif choice == "5":

#         subprocess.run(
#             ["python", "generate_results.py"]
#         )

#         add_log("Results Generated")

#     elif choice == "0":

#         add_log("Exiting...")
#         raise KeyboardInterrupt

#     else:

#         add_log(
#             f"Invalid command: {choice}"
#         )


# # ==========================================
# # MAIN LOOP
# # ==========================================

# def main():

#     layout = create_layout()

#     input_buffer = ""

#     fd = sys.stdin.fileno()
#     old_settings = termios.tcgetattr(fd)

#     try:

#         # cbreak: characters available immediately, echo suppressed,
#         # no conflict with Rich Live's screen rendering
#         tty.setcbreak(fd)

#         with Live(
#             layout,
#             refresh_per_second=10,
#             screen=True
#         ):

#             while True:

#                 key = read_key()

#                 if key:

#                     if key in ("\n", "\r"):

#                         execute_command(
#                             input_buffer
#                         )

#                         input_buffer = ""

#                     elif key in ("\x7f", "\x08"):  # backspace / ctrl+H

#                         input_buffer = (
#                             input_buffer[:-1]
#                         )

#                     elif key == "\x03":  # ctrl+C

#                         raise KeyboardInterrupt

#                     elif key.isprintable():

#                         input_buffer += key

#                 layout["header"].update(
#                     build_header()
#                 )

#                 layout["system"].update(
#                     build_system()
#                 )

#                 layout["center"].update(
#                     build_containers()
#                 )

#                 layout["pcap"].update(
#                     build_pcap()
#                 )

#                 layout["output"].update(
#                     build_output()
#                 )

#                 layout["input"].update(
#                     build_input(
#                         input_buffer
#                     )
#                 )

#                 time.sleep(0.1)

#     finally:

#         termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


# if __name__ == "__main__":

#     try:

#         main()

#     except KeyboardInterrupt:

#         console.print(
#             "[bold red]Exiting...[/]"
#         )



import time
import subprocess
import os
import sys
import tty
import termios
import select

from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.table import Table
from rich.live import Live
from rich.text import Text
from rich.align import Align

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

# ==========================================
# LOG HANDLER
# ==========================================

def add_log(msg):

    timestamp = time.strftime("%H:%M:%S")

    logs.append(
        f"[{timestamp}] {msg}"
    )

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

    title = figlet_format(
        "DECEPTION",
        font="slant"
    )

    return Panel(
        Align.center(
            Text(title, style="bold cyan")
        ),
        border_style="cyan"
    )

# ==========================================
# SYSTEM PANEL
# ==========================================

def build_system():

    uptime = int(
        time.time() - start_time
    )

    table = Table.grid()

    table.add_row(
        "[cyan]System IP[/]",
        get_system_ip()
    )

    table.add_row(
        "[green]CPU[/]",
        f"{get_cpu_usage()} %"
    )

    table.add_row(
        "[magenta]Memory[/]",
        f"{get_memory_usage()} %"
    )

    table.add_row(
        "[yellow]PCAP Files[/]",
        str(get_pcap_count())
    )

    # RESULTS COUNT

    results_count = 0

    if os.path.exists("results_summary.csv"):

        try:

            with open(
                "results_summary.csv",
                "r"
            ) as f:

                results_count = (
                    len(f.readlines()) - 1
                )

        except:
            pass

    table.add_row(
        "[bold yellow]Results[/]",
        str(results_count)
    )

    table.add_row(
        "[white]Uptime[/]",
        f"{uptime}s"
    )

    return Panel(
        table,
        title="[bold cyan]System Status[/]",
        border_style="cyan"
    )

# ==========================================
# CONTAINERS PANEL (Cached)
# ==========================================

def build_containers():

    global last_container_update
    global cached_container_panel

    if (
        time.time()
        - last_container_update
        > 2
        or cached_container_panel is None
    ):

        data = get_running_containers()

        cached_container_panel = Panel(
            data,
            title="[bold green]Active Containers[/]",
            border_style="green"
        )

        last_container_update = time.time()

    return cached_container_panel

# ==========================================
# PCAP + RESULTS STATS
# ==========================================

def build_pcap():

    global last_results_update
    global cached_results_map

    counts = get_service_pcap_counts()

    table = Table()

    table.add_column(
        "Service",
        style="bold magenta"
    )

    table.add_column(
        "Files",
        style="cyan"
    )

    table.add_column(
        "Packets",
        style="green"
    )

    table.add_column(
        "SYN",
        style="yellow"
    )

    table.add_column(
        "RST",
        style="red"
    )

    BASE_DIR = os.path.abspath(
    os.path.dirname(__file__)
)

    summary_file = os.path.join(
        BASE_DIR,
        "results_summary.csv"
    )

    # CACHE RESULTS FILE

    if (
        os.path.exists(summary_file)
        and (
            time.time()
            - last_results_update
            > 2
        )
    ):

        cached_results_map = {}

        try:

            with open(
                summary_file,
                "r"
            ) as f:

                lines = f.readlines()[1:]

                for line in lines:

                    parts = line.strip().split(",")

                    if len(parts) >= 6:

                        service = parts[1].lower()

                        packets = parts[2]

                        syn = parts[3]

                        rst = parts[5]

                        cached_results_map[
                            service
                        ] = (
                            packets,
                            syn,
                            rst
                        )

        except:
            pass

        last_results_update = time.time()

    # BUILD TABLE

    for svc, count in counts.items():

        svc_lower = svc.lower()

        packets = "-"
        syn = "-"
        rst = "-"

        if svc_lower in cached_results_map:

            packets, syn, rst = (
                cached_results_map[
                    svc_lower
                ]
            )

        table.add_row(

            svc.upper(),

            str(count),

            packets,

            syn,

            rst

        )

    return Panel(

        table,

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
        "[1] Start  "
        "[2] Stop  "
        "[3] Rotate  "
        "[4] Show  "
        "[5] Generate  "
        "[0] Exit\n\n",
        style="bold cyan"
    )

    help_text.append(
        "> ",
        style="bold yellow"
    )

    help_text.append(
        buffer,
        style="bold white"
    )

    help_text.append(
        "█",
        style="bold white"
    )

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

        data = get_running_containers()

        add_log("Containers Listed")

        add_log(data)

    elif choice == "5":

        subprocess.run(
            ["python", "generate_results.py"]
        )

        add_log("Results Generated")

    elif choice == "0":

        add_log("Exiting...")
        raise KeyboardInterrupt

    else:

        add_log(
            f"Invalid command: {choice}"
        )

# ==========================================
# MAIN LOOP
# ==========================================

def main():

    layout = create_layout()

    input_buffer = ""

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)

    try:

        tty.setcbreak(fd)

        with Live(
            layout,
            refresh_per_second=15,
            screen=True
        ):

            while True:

                key = read_key()

                if key:

                    if key in ("\n", "\r"):

                        execute_command(
                            input_buffer
                        )

                        input_buffer = ""

                    elif key in ("\x7f", "\x08"):

                        input_buffer = (
                            input_buffer[:-1]
                        )

                    elif key == "\x03":

                        raise KeyboardInterrupt

                    elif key.isprintable():

                        input_buffer += key

                layout["header"].update(
                    build_header()
                )

                layout["system"].update(
                    build_system()
                )

                layout["center"].update(
                    build_containers()
                )

                layout["pcap"].update(
                    build_pcap()
                )

                layout["output"].update(
                    build_output()
                )

                layout["input"].update(
                    build_input(
                        input_buffer
                    )
                )

                time.sleep(0.05)

    finally:

        termios.tcsetattr(
            fd,
            termios.TCSADRAIN,
            old_settings
        )

if __name__ == "__main__":

    try:

        main()

    except KeyboardInterrupt:

        console.print(
            "[bold red]Exiting...[/]"
        )