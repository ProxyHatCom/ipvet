from __future__ import annotations

import re
import socket

import aiohttp
from aiohttp_socks import ProxyConnector

EXIT_IP_URL = "http://ip-api.com/json?fields=query"


def _build_proxy_url(raw: str) -> str:
    """Normalize a proxy string to socks5://... URL format."""
    raw = raw.strip()
    if raw.startswith("socks5://") or raw.startswith("socks://"):
        return raw
    # user:pass@host:port
    if "@" in raw:
        return f"socks5://{raw}"
    # host:port
    if ":" in raw:
        return f"socks5://{raw}"
    return f"socks5://{raw}"


async def resolve_exit_ip(proxy_str: str, timeout: float = 15.0) -> str:
    """Connect through a SOCKS5 proxy and return the exit IP that servers see."""
    proxy_url = _build_proxy_url(proxy_str)
    connector = ProxyConnector.from_url(proxy_url)
    try:
        async with aiohttp.ClientSession(connector=connector) as session:
            async with session.get(
                EXIT_IP_URL,
                timeout=aiohttp.ClientTimeout(total=timeout),
            ) as resp:
                data = await resp.json()
                ip = data.get("query", "")
                if not ip:
                    raise ValueError(f"Could not determine exit IP for proxy: {proxy_str}")
                return ip
    except aiohttp.ClientError as e:
        raise ValueError(f"Failed to connect through proxy {proxy_str}: {e}")
    except Exception as e:
        raise ValueError(f"Failed to connect through proxy {proxy_str}: {e}")


def resolve_to_ip(target: str) -> str:
    """Resolve a proxy string or hostname to an IP address.

    Accepts:
      - Plain IP: 1.2.3.4
      - host:port: proxy.example.com:1080
      - user:pass@host:port: user:pass@proxy.example.com:1080
      - socks5://user:pass@host:port
    """
    target = target.strip()

    # Already an IP?
    if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", target):
        return target

    # Strip protocol
    target = re.sub(r"^socks5?://", "", target)

    # Strip user:pass@
    if "@" in target:
        target = target.rsplit("@", 1)[1]

    # Strip :port
    host = target.split(":")[0]

    # If host is already an IP
    if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", host):
        return host

    # DNS resolve
    try:
        return socket.gethostbyname(host)
    except socket.gaierror:
        raise ValueError(f"Cannot resolve hostname: {host}")
