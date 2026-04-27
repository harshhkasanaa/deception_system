# api/geoip.py

"""
Geo-IP Lookup Module
Extracts source IPs from PCAP files and resolves them
to geographic locations using MaxMind GeoLite2-City.
"""

import os
import ipaddress
import time
from collections import defaultdict

from scapy.all import rdpcap, IP

import geoip2.database
import geoip2.errors

from api.config import LOG_BASE, SERVICES

# ─── Configuration ───────────────────────────────────────────

GEOIP_DB_PATH = "/usr/lib/gophish/static/db/geolite2-city.mmdb"

# Cache TTL in seconds (refresh every 30s to avoid re-parsing)
CACHE_TTL = 30

# ─── In-memory cache ─────────────────────────────────────────

_cache = {
    "data": [],
    "timestamp": 0,
}

_ip_geo_cache = {}  # persistent IP → geo mapping cache


def _is_public_ip(ip_str):
    """Check if an IP address is public (not private/reserved)."""
    try:
        ip = ipaddress.ip_address(ip_str)
        return ip.is_global
    except ValueError:
        return False


def _extract_ips_from_pcaps():
    """
    Walk through all service PCAP directories and extract
    unique source IPs, tracking which services they targeted
    and how many packets were seen.
    """
    # ip -> { "services": set(), "connections": int }
    ip_data = defaultdict(lambda: {"services": set(), "connections": 0})

    for service in SERVICES:
        service_dir = os.path.join(LOG_BASE, service)

        if not os.path.isdir(service_dir):
            continue

        for fname in os.listdir(service_dir):
            if not fname.endswith(".pcap"):
                continue

            fpath = os.path.join(service_dir, fname)

            # Skip tiny files (24 bytes = empty PCAP header only)
            if os.path.getsize(fpath) <= 24:
                continue

            try:
                packets = rdpcap(fpath)

                for pkt in packets:
                    if IP in pkt:
                        src_ip = pkt[IP].src

                        if _is_public_ip(src_ip):
                            ip_data[src_ip]["services"].add(service)
                            ip_data[src_ip]["connections"] += 1

            except Exception:
                # Silently skip malformed PCAPs
                continue

    return ip_data


def _lookup_geo(ip_str, reader):
    """
    Look up geographic info for an IP. Uses persistent
    cache to avoid repeated DB queries.
    """
    if ip_str in _ip_geo_cache:
        return _ip_geo_cache[ip_str]

    try:
        resp = reader.city(ip_str)

        geo = {
            "country": resp.country.name or "Unknown",
            "city": resp.city.name or "Unknown",
            "lat": resp.location.latitude or 0.0,
            "lon": resp.location.longitude or 0.0,
        }

    except geoip2.errors.AddressNotFoundError:
        geo = {
            "country": "Unknown",
            "city": "Unknown",
            "lat": 0.0,
            "lon": 0.0,
        }

    except Exception:
        geo = {
            "country": "Unknown",
            "city": "Unknown",
            "lat": 0.0,
            "lon": 0.0,
        }

    _ip_geo_cache[ip_str] = geo
    return geo


def get_attack_locations():
    """
    Main entry point — returns a list of attacker locations.
    Results are cached for CACHE_TTL seconds.
    """
    now = time.time()

    # Return cached data if fresh
    if _cache["data"] and (now - _cache["timestamp"]) < CACHE_TTL:
        return _cache["data"]

    # Check if GeoIP database exists
    if not os.path.exists(GEOIP_DB_PATH):
        return []

    # Extract IPs from PCAPs
    ip_data = _extract_ips_from_pcaps()

    if not ip_data:
        return []

    results = []

    try:
        reader = geoip2.database.Reader(GEOIP_DB_PATH)

        for ip_str, info in ip_data.items():
            geo = _lookup_geo(ip_str, reader)

            # Skip entries with no valid coordinates
            if geo["lat"] == 0.0 and geo["lon"] == 0.0:
                continue

            results.append({
                "ip": ip_str,
                "country": geo["country"],
                "city": geo["city"],
                "lat": geo["lat"],
                "lon": geo["lon"],
                "services": sorted(list(info["services"])),
                "connections": info["connections"],
            })

        reader.close()

    except Exception:
        pass

    # Sort by connection count descending
    results.sort(key=lambda x: x["connections"], reverse=True)

    # Update cache
    _cache["data"] = results
    _cache["timestamp"] = now

    return results
