from __future__ import annotations

import asyncio

from ipvet.dnsbl import check_blacklists
from ipvet.geoip import lookup_batch, lookup_ip
from ipvet.models import IPInfo, IPReport
from ipvet.scoring import classify_ip, compute_grade, compute_score


async def check_ip(ip: str, timeout: float = 10.0) -> IPReport:
    info, bl_hits = await asyncio.gather(
        lookup_ip(ip, timeout),
        check_blacklists(ip),
    )

    report = IPReport(ip=ip, info=info, blacklist_hits=bl_hits)
    report.ip_type = classify_ip(info)
    report.score = compute_score(report)
    report.grade = compute_grade(report.score)
    return report


async def check_ips(ips: list[str], timeout: float = 10.0) -> list[IPReport]:
    # Use batch API for geo lookups when checking multiple IPs
    infos = await lookup_batch(ips, timeout)
    info_map = {i.ip: i for i in infos}

    # Run all blacklist checks concurrently
    bl_tasks = [check_blacklists(ip) for ip in ips]
    bl_results = await asyncio.gather(*bl_tasks)

    reports: list[IPReport] = []
    for ip, bl_hits in zip(ips, bl_results):
        info = info_map.get(ip, IPInfo(ip=ip))
        report = IPReport(ip=ip, info=info, blacklist_hits=bl_hits)
        report.ip_type = classify_ip(info)
        report.score = compute_score(report)
        report.grade = compute_grade(report.score)
        reports.append(report)

    return reports
