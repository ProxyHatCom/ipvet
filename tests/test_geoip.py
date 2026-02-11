from ipvet.geoip import _parse_response
from ipvet.models import IPInfo


def test_parse_success_response():
    data = {
        "status": "success",
        "country": "United States",
        "countryCode": "US",
        "isp": "Comcast Cable",
        "org": "Comcast Cable Communications",
        "as": "AS7922 Comcast Cable Communications, LLC",
        "hosting": False,
        "proxy": False,
        "mobile": False,
    }
    info = _parse_response(data, "1.2.3.4")
    assert info.ip == "1.2.3.4"
    assert info.country == "United States"
    assert info.country_code == "US"
    assert info.isp == "Comcast Cable"
    assert info.is_datacenter is False
    assert info.is_proxy is False
    assert info.is_mobile is False


def test_parse_datacenter_response():
    data = {
        "status": "success",
        "country": "Germany",
        "countryCode": "DE",
        "isp": "Hetzner Online GmbH",
        "org": "Hetzner",
        "as": "AS24940",
        "hosting": True,
        "proxy": False,
        "mobile": False,
    }
    info = _parse_response(data, "5.6.7.8")
    assert info.is_datacenter is True
    assert info.country_code == "DE"


def test_parse_failed_response():
    data = {"status": "fail", "message": "reserved range"}
    info = _parse_response(data, "192.168.1.1")
    assert info.ip == "192.168.1.1"
    assert info.country == ""
    assert info.isp == ""


def test_parse_proxy_detected():
    data = {
        "status": "success",
        "country": "US",
        "countryCode": "US",
        "isp": "VPN Provider",
        "org": "VPN",
        "as": "AS12345",
        "hosting": True,
        "proxy": True,
        "mobile": False,
    }
    info = _parse_response(data, "10.0.0.1")
    assert info.is_proxy is True
    assert info.is_datacenter is True
