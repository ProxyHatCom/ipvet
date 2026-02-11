from ipvet.models import BlacklistHit, IPInfo, IPReport
from ipvet.scoring import classify_ip, compute_grade, compute_score


def _make_report(
    listed: int = 0,
    total: int = 12,
    is_datacenter: bool = False,
    is_proxy: bool = False,
    is_mobile: bool = False,
) -> IPReport:
    hits = []
    for i in range(total):
        hits.append(BlacklistHit(name=f"bl-{i}", listed=i < listed))
    info = IPInfo(
        ip="1.2.3.4",
        is_datacenter=is_datacenter,
        is_proxy=is_proxy,
        is_mobile=is_mobile,
    )
    return IPReport(ip="1.2.3.4", info=info, blacklist_hits=hits)


def test_clean_residential():
    r = _make_report(listed=0)
    assert compute_score(r) == 100
    assert compute_grade(100) == "A"


def test_one_blacklist_hit():
    r = _make_report(listed=1)
    assert compute_score(r) == 93


def test_datacenter_penalty():
    r = _make_report(listed=0, is_datacenter=True)
    assert compute_score(r) == 90


def test_proxy_penalty():
    r = _make_report(listed=0, is_proxy=True)
    assert compute_score(r) == 85


def test_datacenter_plus_proxy():
    r = _make_report(listed=0, is_datacenter=True, is_proxy=True)
    assert compute_score(r) == 75


def test_heavily_blacklisted():
    r = _make_report(listed=10)
    # 10 * 7 = 70 penalty
    assert compute_score(r) == 30
    assert compute_grade(30) == "D"


def test_max_blacklist_penalty_caps():
    r = _make_report(listed=12)
    # 12 * 7 = 84, capped at 70
    assert compute_score(r) == 30


def test_worst_case():
    r = _make_report(listed=12, is_datacenter=True, is_proxy=True)
    # 70 + 10 + 15 = 95, 100 - 95 = 5
    assert compute_score(r) == 5
    assert compute_grade(5) == "F"


def test_classify_residential():
    info = IPInfo(ip="1.2.3.4")
    assert classify_ip(info) == "Residential"


def test_classify_datacenter():
    info = IPInfo(ip="1.2.3.4", is_datacenter=True)
    assert classify_ip(info) == "Datacenter"


def test_classify_mobile():
    info = IPInfo(ip="1.2.3.4", is_mobile=True)
    assert classify_ip(info) == "Mobile"


def test_classify_proxy():
    info = IPInfo(ip="1.2.3.4", is_proxy=True)
    assert classify_ip(info) == "Proxy/VPN"


def test_mobile_takes_priority():
    # Mobile + datacenter → Mobile wins
    info = IPInfo(ip="1.2.3.4", is_mobile=True, is_datacenter=True)
    assert classify_ip(info) == "Mobile"


def test_grade_boundaries():
    assert compute_grade(100) == "A"
    assert compute_grade(80) == "A"
    assert compute_grade(79) == "B"
    assert compute_grade(60) == "B"
    assert compute_grade(59) == "C"
    assert compute_grade(40) == "C"
    assert compute_grade(39) == "D"
    assert compute_grade(20) == "D"
    assert compute_grade(19) == "F"
    assert compute_grade(0) == "F"
