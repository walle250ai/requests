"""Tests for the new features: Session.default_timeout and Response.retry_after"""

import datetime
import pickle
from unittest import mock

import pytest

import requests
from requests.models import Response
from requests.structures import CaseInsensitiveDict


class TestSessionDefaultTimeout:
    """Tests for Session.default_timeout feature."""

    def test_default_timeout_is_none_initially(self):
        """Session.default_timeout should be None initially."""
        s = requests.Session()
        assert s.default_timeout is None

    def test_default_timeout_passed_to_request(self):
        """When default_timeout is set, it should be passed to requests."""
        s = requests.Session()
        s.default_timeout = 5

        captured_timeout = {}

        def mock_send(adapter, request, **kwargs):
            captured_timeout["value"] = kwargs.get("timeout")
            resp = Response()
            resp.status_code = 200
            resp._content = b"OK"
            resp.raw = mock.MagicMock()
            resp.raw.headers = CaseInsensitiveDict()
            resp.raw.version = 11
            resp.raw.status = 200
            resp.raw.reason = "OK"
            resp.raw._original_response = mock.MagicMock()
            return resp

        with mock.patch.object(
            requests.adapters.HTTPAdapter, "send", mock_send
        ):
            s.get("http://example.com")

        assert captured_timeout["value"] == 5

    def test_default_timeout_not_set_explicit_timeout_works(self):
        """When user explicitly passes timeout=None, it should override default_timeout."""
        s = requests.Session()
        s.default_timeout = 5

        captured_timeout = {}

        def mock_send(adapter, request, **kwargs):
            captured_timeout["value"] = kwargs.get("timeout")
            resp = Response()
            resp.status_code = 200
            resp._content = b"OK"
            resp.raw = mock.MagicMock()
            resp.raw.headers = CaseInsensitiveDict()
            resp.raw.version = 11
            resp.raw.status = 200
            resp.raw.reason = "OK"
            resp.raw._original_response = mock.MagicMock()
            return resp

        with mock.patch.object(
            requests.adapters.HTTPAdapter, "send", mock_send
        ):
            s.get("http://example.com", timeout=None)

        assert captured_timeout["value"] is None

    def test_explicit_timeout_overrides_default(self):
        """When user explicitly passes timeout, it should override default_timeout."""
        s = requests.Session()
        s.default_timeout = 5

        captured_timeout = {}

        def mock_send(adapter, request, **kwargs):
            captured_timeout["value"] = kwargs.get("timeout")
            resp = Response()
            resp.status_code = 200
            resp._content = b"OK"
            resp.raw = mock.MagicMock()
            resp.raw.headers = CaseInsensitiveDict()
            resp.raw.version = 11
            resp.raw.status = 200
            resp.raw.reason = "OK"
            resp.raw._original_response = mock.MagicMock()
            return resp

        with mock.patch.object(
            requests.adapters.HTTPAdapter, "send", mock_send
        ):
            s.get("http://example.com", timeout=10)

        assert captured_timeout["value"] == 10

    def test_default_timeout_pickleable(self):
        """Session.default_timeout should be preserved through pickle."""
        s = requests.Session()
        s.default_timeout = 5

        pickled = pickle.dumps(s)
        unpickled = pickle.loads(pickled)

        assert unpickled.default_timeout == 5

    def test_default_timeout_none_pickleable(self):
        """Session.default_timeout as None should be preserved through pickle."""
        s = requests.Session()
        s.default_timeout = None

        pickled = pickle.dumps(s)
        unpickled = pickle.loads(pickled)

        assert unpickled.default_timeout is None


class TestResponseRetryAfter:
    """Tests for Response.retry_after feature."""

    def test_retry_after_none_when_no_header(self):
        """retry_after should return None when no Retry-After header."""
        resp = Response()
        resp.headers = CaseInsensitiveDict()
        assert resp.retry_after is None

    def test_retry_after_integer(self):
        """retry_after should parse integer seconds format."""
        resp = Response()
        resp.headers = CaseInsensitiveDict({"Retry-After": "120"})
        assert resp.retry_after == 120

    def test_retry_after_integer_with_whitespace(self):
        """retry_after should handle whitespace around integer."""
        resp = Response()
        resp.headers = CaseInsensitiveDict({"Retry-After": "  120  "})
        assert resp.retry_after == 120

    def test_retry_after_http_date_future(self):
        """retry_after should parse HTTP date format and return seconds from now."""
        future_time = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(
            seconds=120
        )
        http_date = future_time.strftime("%a, %d %b %Y %H:%M:%S GMT")

        resp = Response()
        resp.headers = CaseInsensitiveDict({"Retry-After": http_date})

        result = resp.retry_after
        assert isinstance(result, int)
        assert 110 <= result <= 130

    def test_retry_after_http_date_past(self):
        """retry_after should return 0 for HTTP date in the past."""
        past_time = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(
            seconds=120
        )
        http_date = past_time.strftime("%a, %d %b %Y %H:%M:%S GMT")

        resp = Response()
        resp.headers = CaseInsensitiveDict({"Retry-After": http_date})

        assert resp.retry_after == 0

    def test_retry_after_invalid_value(self):
        """retry_after should return None for invalid values."""
        resp = Response()
        resp.headers = CaseInsensitiveDict({"Retry-After": "invalid"})
        assert resp.retry_after is None

    def test_retry_after_empty_string(self):
        """retry_after should return None for empty string."""
        resp = Response()
        resp.headers = CaseInsensitiveDict({"Retry-After": ""})
        assert resp.retry_after is None

    def test_retry_after_case_insensitive(self):
        """Retry-After header should be case-insensitive."""
        resp = Response()
        resp.headers = CaseInsensitiveDict({"retry-after": "60"})
        assert resp.retry_after == 60
