"""Tests for client_ip utility."""

from unittest.mock import MagicMock

from utils.client_ip import get_client_ip


class TestGetClientIP:
    """Test cases for get_client_ip."""

    def test_x_forwarded_for_single(self):
        request = MagicMock()
        request.headers = {"x-forwarded-for": "1.2.3.4"}
        assert get_client_ip(request) == "1.2.3.4"

    def test_x_forwarded_for_multiple(self):
        request = MagicMock()
        request.headers = {"x-forwarded-for": "1.2.3.4, 10.0.0.1, 172.16.0.1"}
        assert get_client_ip(request) == "1.2.3.4"

    def test_x_real_ip(self):
        request = MagicMock()
        request.headers = {"x-real-ip": "5.6.7.8"}
        assert get_client_ip(request) == "5.6.7.8"

    def test_x_forwarded_for_takes_priority(self):
        request = MagicMock()
        request.headers = {
            "x-forwarded-for": "1.2.3.4",
            "x-real-ip": "5.6.7.8",
        }
        assert get_client_ip(request) == "1.2.3.4"

    def test_falls_back_to_client_host(self):
        request = MagicMock()
        request.headers = {}
        request.client.host = "127.0.0.1"
        assert get_client_ip(request) == "127.0.0.1"

    def test_no_client_returns_unknown(self):
        request = MagicMock()
        request.headers = {}
        request.client = None
        assert get_client_ip(request) == "unknown"

    def test_strips_whitespace(self):
        request = MagicMock()
        request.headers = {"x-forwarded-for": "  1.2.3.4  "}
        assert get_client_ip(request) == "1.2.3.4"
