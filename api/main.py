# api/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.docker_utils import get_running_containers
from api.stats import get_pcap_stats
from api.geoip import get_attack_locations
from api.config import ROTATION_INTERVAL

import time

app = FastAPI(
    title="Dynamic Dockerized Deception System API"
)

# Allow frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

start_time = time.time()


@app.get("/")
def root():
    return {
        "message":
        "DDDS Deception API Running"
    }


@app.get("/status")
def system_status():

    containers = get_running_containers()

    return {
        "containers": containers
    }


@app.get("/pcap-stats")
def pcap_stats():

    stats = get_pcap_stats()

    return stats


@app.get("/rotation")
def rotation_timer():

    elapsed = int(time.time() - start_time)

    remaining = (
        ROTATION_INTERVAL -
        (elapsed % ROTATION_INTERVAL)
    )

    return {
        "interval": ROTATION_INTERVAL,
        "remaining_seconds": remaining
    }
    
@app.post("/start")
def start_honeypots():

    try:

        subprocess.Popen(
            ["bash", "scripts/launch_randomport.sh"]
        )

        return {
            "status": "Honeypots starting"
        }

    except Exception as e:

        return {
            "error": str(e)
        }


@app.post("/stop")
def stop_honeypots():

    try:

        subprocess.call(
            ["docker", "stop",
             "deception_ssh",
             "deception_http",
             "deception_ftp",
             "deception_telnet",
             "deception_smtp"]
        )

        return {
            "status": "Stopped"
        }

    except Exception as e:

        return {
            "error": str(e)
        }


@app.post("/rotate")
def rotate_ports():

    try:

        subprocess.Popen(
            ["bash", "scripts/launch_randomport.sh"]
        )

        return {
            "status": "Rotation triggered"
        }

    except Exception as e:

        return {
            "error": str(e)
        }


@app.get("/attack-locations")
def attack_locations():

    locations = get_attack_locations()

    return locations