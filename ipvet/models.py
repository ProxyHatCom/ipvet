from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class IPInfo:
    ip: str
    country: str = ""
    country_code: str = ""
    isp: str = ""
    org: str = ""
    asn: str = ""
    is_datacenter: bool = False
    is_proxy: bool = False
    is_mobile: bool = False


@dataclass
class BlacklistHit:
    name: str
    listed: bool
    response: str = ""


@dataclass
class IPReport:
    ip: str
    info: IPInfo
    blacklist_hits: list[BlacklistHit] = field(default_factory=list)
    score: int = 100
    grade: str = "A"
    ip_type: str = "Unknown"
    error: str = ""

    @property
    def listed_count(self) -> int:
        return sum(1 for h in self.blacklist_hits if h.listed)

    @property
    def total_checked(self) -> int:
        return len(self.blacklist_hits)

    def to_dict(self) -> dict:
        return {
            "ip": self.ip,
            "score": self.score,
            "grade": self.grade,
            "type": self.ip_type,
            "country": self.info.country_code,
            "isp": self.info.isp,
            "org": self.info.org,
            "asn": self.info.asn,
            "is_datacenter": self.info.is_datacenter,
            "is_proxy": self.info.is_proxy,
            "is_mobile": self.info.is_mobile,
            "blacklists_checked": self.total_checked,
            "blacklists_listed": self.listed_count,
            "blacklists": [
                {"name": h.name, "listed": h.listed}
                for h in self.blacklist_hits
            ],
            "error": self.error,
        }
