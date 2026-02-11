from ipvet.models import BlacklistHit, IPInfo, IPReport


def test_listed_count():
    hits = [
        BlacklistHit(name="a", listed=True),
        BlacklistHit(name="b", listed=False),
        BlacklistHit(name="c", listed=True),
    ]
    r = IPReport(ip="1.2.3.4", info=IPInfo(ip="1.2.3.4"), blacklist_hits=hits)
    assert r.listed_count == 2
    assert r.total_checked == 3


def test_to_dict():
    info = IPInfo(
        ip="1.2.3.4",
        country="United States",
        country_code="US",
        isp="Comcast",
        org="Comcast Cable",
        asn="AS7922",
        is_datacenter=False,
        is_proxy=False,
        is_mobile=False,
    )
    hits = [BlacklistHit(name="Spamhaus", listed=False)]
    r = IPReport(
        ip="1.2.3.4",
        info=info,
        blacklist_hits=hits,
        score=100,
        grade="A",
        ip_type="Residential",
    )
    d = r.to_dict()
    assert d["ip"] == "1.2.3.4"
    assert d["score"] == 100
    assert d["grade"] == "A"
    assert d["type"] == "Residential"
    assert d["country"] == "US"
    assert d["isp"] == "Comcast"
    assert d["blacklists_listed"] == 0
    assert d["blacklists_checked"] == 1
    assert len(d["blacklists"]) == 1
    assert d["blacklists"][0]["name"] == "Spamhaus"
    assert d["blacklists"][0]["listed"] is False


def test_empty_report_defaults():
    r = IPReport(ip="1.2.3.4", info=IPInfo(ip="1.2.3.4"))
    assert r.listed_count == 0
    assert r.total_checked == 0
    assert r.score == 100
    assert r.grade == "A"
