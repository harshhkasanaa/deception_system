import subprocess
import os

BASE_DIR = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        ".."
    )
)

SCRIPT_PATH = os.path.join(
    BASE_DIR,
    "scripts",
    "launch_randomport.sh"
)


def run_command(cmd):

    try:

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True
        )

        output = result.stdout + result.stderr

        if not output.strip():
            output = "[+] Command completed"

        return output

    except Exception as e:

        return f"[ERROR] {str(e)}"


# ============================
# NON-BLOCKING START
# ============================

def start_honeypots():

    try:

        subprocess.Popen(
            ["bash", SCRIPT_PATH],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

        return "[+] Honeypots starting in background..."

    except Exception as e:

        return f"[ERROR] {str(e)}"


# ============================

def stop_honeypots():

    ids = subprocess.getoutput(
        "docker ps -q"
    ).split()

    if not ids:
        return "[!] No containers running"

    return run_command(
        ["docker", "stop"] + ids
    )


# ============================

def rotate_ports():

    stop_honeypots()

    return start_honeypots()


# ============================

def get_running_containers():

    return run_command(
        ["docker", "ps"]
    )