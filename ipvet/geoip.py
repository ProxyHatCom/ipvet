from __future__ import annotations

import aiohttp

from ipvet.models import IPInfo

GEO_API = "http://ip-api.com/json/{ip}?fields=status,message,country,countryCode,isp,org,as,hosting,proxy,mobile"
BATCH_API = "http://ip-api.com/batch?fields=query,status,message,country,countryCode,isp,org,as,hosting,proxy,mobile"

# ip-api free tier: 45 requests/minute for single, 15 requests/minute for batch (100 IPs each)
BATCH_SIZE = 100


def _parse_response(data: dict, ip: str) -> IPInfo:
    if data.get("status") != "success":
        return IPInfo(ip=ip)
    return IPInfo(
        ip=ip,
        country=data.get("country", ""),
        country_code=data.get("countryCode", ""),
        isp=data.get("isp", ""),
        org=data.get("org", ""),
        asn=data.get("as", ""),
        is_datacenter=data.get("hosting", False),
        is_proxy=data.get("proxy", False),
        is_mobile=data.get("mobile", False),
    )


async def lookup_ip(ip: str, timeout: float = 10.0) -> IPInfo:
    url = GEO_API.format(ip=ip)
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=timeout)) as resp:
                data = await resp.json()
                return _parse_response(data, ip)
    except Exception:
        return IPInfo(ip=ip)


async def lookup_batch(ips: list[str], timeout: float = 10.0) -> list[IPInfo]:
    results: list[IPInfo] = []
    try:
        async with aiohttp.ClientSession() as session:
            for i in range(0, len(ips), BATCH_SIZE):
                batch = ips[i : i + BATCH_SIZE]
                payload = [{"query": ip} for ip in batch]
                async with session.post(
                    BATCH_API,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=timeout),
                ) as resp:
                    data = await resp.json()
                    for item in data:
                        ip = item.get("query", "")
                        results.append(_parse_response(item, ip))
    except Exception:
        for ip in ips:
            if not any(r.ip == ip for r in results):
                results.append(IPInfo(ip=ip))
    return results
