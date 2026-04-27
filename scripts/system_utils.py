import socket
import psutil


def get_system_ip():

    try:

        s = socket.socket(
            socket.AF_INET,
            socket.SOCK_DGRAM
        )

        s.connect(("8.8.8.8", 80))

        ip = s.getsockname()[0]

        s.close()

        return ip

    except:

        return "127.0.0.1"


def get_cpu_usage():

    return psutil.cpu_percent(
        interval=0.5
    )


def get_memory_usage():

    mem = psutil.virtual_memory()

    return mem.percent