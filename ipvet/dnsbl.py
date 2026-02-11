from __future__ import annotations

import asyncio
import socket

from ipvet.models import BlacklistHit

# Major DNS-based blacklists. These are queried via reverse-IP DNS lookup.
# A successful DNS resolution means the IP is listed.
BLACKLISTS: list[tuple[str, str]] = [
    ("Spamhaus ZEN", "zen.spamhaus.org"),
    ("Barracuda", "b.barracudacentral.org"),
    ("SpamCop", "bl.spamcop.net"),
    ("SORBS", "dnsbl.sorbs.net"),
    ("S5H", "all.s5h.net"),
    ("UCEProtect-1", "dnsbl-1.uceprotect.net"),
    ("DroneRL", "dnsbl.dronebl.org"),
    ("InterServer", "rbl.interserver.net"),
    ("WPBL", "db.wpbl.info"),
    ("PSBL", "psbl.surriel.com"),
    ("Mailspike", "bl.mailspike.net"),
    ("BlockList.de", "bl.blocklist.de"),
]


def _reverse_ip(ip: str) -> str:
    return ".".join(reversed(ip.split(".")))


async def _check_single(ip: str, name: str, zone: str) -> BlacklistHit:
    query = f"{_reverse_ip(ip)}.{zone}"
    loop = asyncio.get_event_loop()
    try:
        result = await loop.run_in_executor(None, socket.gethostbyname, query)
        # Valid DNSBL responses are always in the 127.0.0.x range.
        # Anything else (e.g. 127.241.x.x) is DNS hijacking / NXDOMAIN redirection.
        if result.startswith("127.0.0."):
            return BlacklistHit(name=name, listed=True, response=result)
        return BlacklistHit(name=name, listed=False)
    except socket.gaierror:
        return BlacklistHit(name=name, listed=False)
    except Exception:
        return BlacklistHit(name=name, listed=False)


async def check_blacklists(ip: str) -> list[BlacklistHit]:
    tasks = [_check_single(ip, name, zone) for name, zone in BLACKLISTS]
    return await asyncio.gather(*tasks)
