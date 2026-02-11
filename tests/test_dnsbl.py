from ipvet.dnsbl import _reverse_ip, BLACKLISTS


def test_reverse_ip():
    assert _reverse_ip("1.2.3.4") == "4.3.2.1"


def test_reverse_ip_real():
    assert _reverse_ip("192.168.1.1") == "1.1.168.192"


def test_blacklists_not_empty():
    assert len(BLACKLISTS) >= 10


def test_blacklists_have_names_and_zones():
    for name, zone in BLACKLISTS:
        assert name, "Blacklist name must not be empty"
        assert "." in zone, f"Zone {zone} doesn't look like a domain"
