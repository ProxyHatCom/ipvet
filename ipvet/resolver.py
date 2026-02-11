from __future__ import annotations

import re
import socket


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
