from __future__ import annotations

from ipvet.models import IPInfo, IPReport


def classify_ip(info: IPInfo) -> str:
    if info.is_mobile:
        return "Mobile"
    if info.is_datacenter:
        return "Datacenter"
    if info.is_proxy:
        return "Proxy/VPN"
    return "Residential"


def compute_score(report: IPReport) -> int:
    score = 100

    # Blacklist penalties: -7 per hit, max -70
    bl_penalty = min(report.listed_count * 7, 70)
    score -= bl_penalty

    # Datacenter IPs are lower quality for scraping
    if report.info.is_datacenter:
        score -= 10

    # Known proxy/VPN flag
    if report.info.is_proxy:
        score -= 15

    return max(0, min(100, score))


def compute_grade(score: int) -> str:
    if score >= 80:
        return "A"
    if score >= 60:
        return "B"
    if score >= 40:
        return "C"
    if score >= 20:
        return "D"
    return "F"
