# api/config.py

LOG_BASE = "logs"

SERVICES = [
    "ssh",
    "http",
    "ftp",
    "telnet",
    "smtp"
]

ROTATION_INTERVAL = 300   # seconds (5 minutes)