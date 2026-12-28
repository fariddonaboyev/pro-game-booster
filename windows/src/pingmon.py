"""Server ping monitoring."""
import socket
import time

SERVERS = {
    "Europe": "euw1.pubgmobile.com",
    "Asia": "asia.pubgmobile.com",
    "Middle East": "me.pubgmobile.com",
    "North America": "na.pubgmobile.com",
}


def tcp_ping(host, port=443, timeout=2.0):
    try:
        start = time.perf_counter()
        with socket.create_connection((host, port), timeout=timeout):
            pass
        return round((time.perf_counter() - start) * 1000)
    except Exception:
        return -1


def measure_all():
    return {region: tcp_ping(host) for region, host in SERVERS.items()}


def quality(ping):
    if ping < 0:
        return "Ulanmadi"
    if ping < 40:
        return "A'lo"
    if ping < 70:
        return "Yaxshi"
    if ping < 110:
        return "O'rtacha"
    return "Yomon"
