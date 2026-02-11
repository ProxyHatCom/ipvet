from unittest.mock import patch
import socket

import pytest

from ipvet.resolver import resolve_to_ip


def test_plain_ip():
    assert resolve_to_ip("1.2.3.4") == "1.2.3.4"


def test_ip_with_whitespace():
    assert resolve_to_ip("  1.2.3.4  ") == "1.2.3.4"


def test_host_port():
    # We can't predict DNS resolution, but we can test that
    # stripping works correctly for IP-based inputs
    assert resolve_to_ip("1.2.3.4:1080") == "1.2.3.4"


def test_user_pass_at_host_port():
    assert resolve_to_ip("user:pass@1.2.3.4:1080") == "1.2.3.4"


def test_socks5_url():
    assert resolve_to_ip("socks5://user:pass@1.2.3.4:1080") == "1.2.3.4"


def test_socks_url():
    assert resolve_to_ip("socks://1.2.3.4:1080") == "1.2.3.4"


def test_unresolvable_host():
    with patch("ipvet.resolver.socket.gethostbyname", side_effect=socket.gaierror):
        with pytest.raises(ValueError, match="Cannot resolve"):
            resolve_to_ip("unresolvable.invalid:1080")


def test_complex_password_with_at():
    assert resolve_to_ip("user:p@ss@1.2.3.4:1080") == "1.2.3.4"
