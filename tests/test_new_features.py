"""Tests for the new features: Session.default_timeout and Response.retry_after"""

import datetime
import pickle
from unittest import mock

import pytest

import requests
from requests.models import Response
from requests.sessions import validate_timeout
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

    def test_default_timeout_tuple_passed_to_request(self):
        """When default_timeout is set to a tuple, it should be passed as-is to requests."""
        s = requests.Session()
        s.default_timeout = (3.05, 10)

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

        assert captured_timeout["value"] == (3.05, 10)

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

    def test_default_timeout_tuple_pickleable(self):
        """Session.default_timeout as tuple should be preserved through pickle."""
        s = requests.Session()
        s.default_timeout = (3.05, 10)

        pickled = pickle.dumps(s)
        unpickled = pickle.loads(pickled)

        assert unpickled.default_timeout == (3.05, 10)

    def test_default_timeout_none_pickleable(self):
        """Session.default_timeout as None should be preserved through pickle."""
        s = requests.Session()
        s.default_timeout = None

        pickled = pickle.dumps(s)
        unpickled = pickle.loads(pickled)

        assert unpickled.default_timeout is None


class TestValidateTimeout:
    """Tests for validate_timeout function."""

    def test_validate_timeout_none(self):
        """validate_timeout should return None unchanged."""
        assert validate_timeout(None) is None

    def test_validate_timeout_positive_float(self):
        """validate_timeout should accept positive float values."""
        assert validate_timeout(5) == 5
        assert validate_timeout(5.5) == 5.5
        assert validate_timeout(0.1) == 0.1

    def test_validate_timeout_positive_tuple(self):
        """validate_timeout should accept tuples with positive values."""
        assert validate_timeout((3.05, 10)) == (3.05, 10)
        assert validate_timeout((0.5, 0.5)) == (0.5, 0.5)

    def test_validate_timeout_tuple_with_zero_connect(self):
        """validate_timeout should raise ValueError for tuple with non-positive connect timeout."""
        with pytest.raises(ValueError) as excinfo:
            validate_timeout((0, 5))
        assert "connect timeout" in str(excinfo.value).lower()
        assert "positive" in str(excinfo.value).lower()

    def test_validate_timeout_tuple_with_negative_read(self):
        """validate_timeout should raise ValueError for tuple with non-positive read timeout."""
        with pytest.raises(ValueError) as excinfo:
            validate_timeout((3, -1))
        assert "read timeout" in str(excinfo.value).lower()
        assert "positive" in str(excinfo.value).lower()

    def test_validate_timeout_tuple_with_both_nonpositive(self):
        """validate_timeout should raise ValueError for tuple with both values non-positive."""
        with pytest.raises(ValueError):
            validate_timeout((0, 0))

    def test_validate_timeout_negative_scalar(self):
        """validate_timeout should raise ValueError for negative scalar timeout."""
        with pytest.raises(ValueError) as excinfo:
            validate_timeout(-1)
        assert "positive" in str(excinfo.value).lower()

    def test_validate_timeout_zero_scalar(self):
        """validate_timeout should raise ValueError for zero scalar timeout."""
        with pytest.raises(ValueError) as excinfo:
            validate_timeout(0)
        assert "positive" in str(excinfo.value).lower()

    def test_validate_timeout_invalid_tuple_length(self):
        """validate_timeout should raise ValueError for tuple with invalid length."""
        with pytest.raises(ValueError) as excinfo:
            validate_timeout((1,))
        assert "exactly two elements" in str(excinfo.value).lower()

        with pytest.raises(ValueError):
            validate_timeout((1, 2, 3))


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


class TestResponseRetryAfterDatetime:
    """Tests for Response.retry_after_datetime feature."""

    def test_retry_after_datetime_none_when_no_header(self):
        """retry_after_datetime should return None when no Retry-After header."""
        resp = Response()
        resp.headers = CaseInsensitiveDict()
        assert resp.retry_after_datetime is None

    def test_retry_after_datetime_integer_format(self):
        """retry_after_datetime should return current time + seconds for integer format."""
        resp = Response()
        resp.headers = CaseInsensitiveDict({"Retry-After": "120"})

        before = datetime.datetime.now(datetime.timezone.utc)
        result = resp.retry_after_datetime
        after = datetime.datetime.now(datetime.timezone.utc)

        assert result is not None
        assert result.tzinfo is not None
        assert result.tzinfo == datetime.timezone.utc

        expected_lower = before + datetime.timedelta(seconds=115)
        expected_upper = after + datetime.timedelta(seconds=125)
        assert expected_lower <= result <= expected_upper

    def test_retry_after_datetime_http_date_format(self):
        """retry_after_datetime should return timezone-aware datetime for HTTP date format."""
        future_time = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(
            seconds=120
        )
        future_time = future_time.replace(microsecond=0)
        http_date = future_time.strftime("%a, %d %b %Y %H:%M:%S GMT")

        resp = Response()
        resp.headers = CaseInsensitiveDict({"Retry-After": http_date})

        result = resp.retry_after_datetime
        assert result is not None
        assert result.tzinfo is not None
        assert result.tzinfo == datetime.timezone.utc
        assert result == future_time

    def test_retry_after_datetime_invalid_value(self):
        """retry_after_datetime should return None for invalid values."""
        resp = Response()
        resp.headers = CaseInsensitiveDict({"Retry-After": "invalid"})
        assert resp.retry_after_datetime is None

    def test_retry_after_datetime_consistent_with_retry_after(self):
        """retry_after_datetime should be consistent with retry_after.

        retry_after_datetime - current time should approximately equal retry_after seconds.
        """
        resp = Response()
        resp.headers = CaseInsensitiveDict({"Retry-After": "60"})

        before = datetime.datetime.now(datetime.timezone.utc)
        retry_after_dt = resp.retry_after_datetime
        retry_after_sec = resp.retry_after
        after = datetime.datetime.now(datetime.timezone.utc)

        assert retry_after_dt is not None
        assert retry_after_sec is not None

        expected_seconds = int((retry_after_dt - before).total_seconds())
        assert abs(expected_seconds - retry_after_sec) <= 2

    def test_retry_after_datetime_http_date_consistent(self):
        """retry_after and retry_after_datetime should be consistent for HTTP date format."""
        future_time = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(
            seconds=120
        )
        http_date = future_time.strftime("%a, %d %b %Y %H:%M:%S GMT")

        resp = Response()
        resp.headers = CaseInsensitiveDict({"Retry-After": http_date})

        retry_after_dt = resp.retry_after_datetime
        retry_after_sec = resp.retry_after

        assert retry_after_dt is not None
        assert retry_after_sec is not None

        now = datetime.datetime.now(datetime.timezone.utc)
        calculated_seconds = max(0, int((retry_after_dt - now).total_seconds()))
        assert abs(calculated_seconds - retry_after_sec) <= 2


class TestSessionDefaultTimeoutProperty:
    """Tests for Session.default_timeout as a @property with validation."""

    def test_default_timeout_setter_raises_on_negative(self):
        """Setting default_timeout = -1 should raise ValueError immediately."""
        s = requests.Session()
        with pytest.raises(ValueError) as excinfo:
            s.default_timeout = -1
        assert "positive" in str(excinfo.value).lower()

    def test_default_timeout_setter_raises_on_zero_tuple(self):
        """Setting default_timeout = (0, 5) should raise ValueError immediately."""
        s = requests.Session()
        with pytest.raises(ValueError) as excinfo:
            s.default_timeout = (0, 5)
        assert "connect timeout" in str(excinfo.value).lower()

    def test_default_timeout_setter_raises_on_negative_tuple(self):
        """Setting default_timeout = (-1, 3) should raise ValueError immediately."""
        s = requests.Session()
        with pytest.raises(ValueError) as excinfo:
            s.default_timeout = (-1, 3)
        assert "connect timeout" in str(excinfo.value).lower()

    def test_default_timeout_setter_accepts_valid_tuple(self):
        """Setting default_timeout = (1.5, 3) should succeed."""
        s = requests.Session()
        s.default_timeout = (1.5, 3)
        assert s.default_timeout == (1.5, 3)

    def test_default_timeout_setter_accepts_valid_scalar(self):
        """Setting default_timeout = 5 should succeed."""
        s = requests.Session()
        s.default_timeout = 5
        assert s.default_timeout == 5

    def test_default_timeout_setter_accepts_none(self):
        """Setting default_timeout = None should succeed."""
        s = requests.Session()
        s.default_timeout = None
        assert s.default_timeout is None

    def test_default_timeout_init_goes_through_setter(self):
        """Verify that __init__ uses the property setter path."""
        s = requests.Session()
        assert s.default_timeout is None
        assert hasattr(s, "_default_timeout")


class TestSessionDefaultParams:
    """Tests for Session.default_params feature."""

    def test_default_params_appears_in_request_url(self):
        """default_params keys should appear in the prepared request URL."""
        s = requests.Session()
        s.default_params = {"api_key": "secret123", "version": "v1"}

        req = requests.Request("GET", "http://example.com/api")
        prepped = s.prepare_request(req)

        assert "api_key=secret123" in prepped.url
        assert "version=v1" in prepped.url

    def test_request_params_override_default_params(self):
        """Request params should override default_params with the same key."""
        s = requests.Session()
        s.default_params = {"api_key": "secret123", "version": "v1"}

        req = requests.Request("GET", "http://example.com/api", params={"version": "v2"})
        prepped = s.prepare_request(req)

        assert "api_key=secret123" in prepped.url
        assert "version=v2" in prepped.url
        assert "version=v1" not in prepped.url

    def test_default_params_empty_no_regression(self):
        """default_params={} should have no effect on existing behavior."""
        s1 = requests.Session()
        s1.default_params = {}

        s2 = requests.Session()

        req1 = requests.Request("GET", "http://example.com/api", params={"foo": "bar"})
        prepped1 = s1.prepare_request(req1)

        req2 = requests.Request("GET", "http://example.com/api", params={"foo": "bar"})
        prepped2 = s2.prepare_request(req2)

        assert prepped1.url == prepped2.url

    def test_default_params_pickleable(self):
        """Session with default_params should be picklable."""
        s = requests.Session()
        s.default_params = {"api_key": "secret123", "version": "v1"}

        pickled = pickle.dumps(s)
        unpickled = pickle.loads(pickled)

        assert unpickled.default_params == {"api_key": "secret123", "version": "v1"}

    def test_default_params_empty_dict_pickleable(self):
        """Session with default_params={} should be picklable."""
        s = requests.Session()
        s.default_params = {}

        pickled = pickle.dumps(s)
        unpickled = pickle.loads(pickled)

        assert unpickled.default_params == {}

    def test_default_params_merged_with_session_params(self):
        """default_params should be merged with existing self.params."""
        s = requests.Session()
        s.params = {"session_key": "session_val"}
        s.default_params = {"default_key": "default_val"}

        req = requests.Request("GET", "http://example.com/api")
        prepped = s.prepare_request(req)

        assert "session_key=session_val" in prepped.url
        assert "default_key=default_val" in prepped.url

    def test_default_params_overrides_session_params(self):
        """default_params should take precedence over self.params."""
        s = requests.Session()
        s.params = {"key": "session_value"}
        s.default_params = {"key": "default_value"}

        req = requests.Request("GET", "http://example.com/api")
        prepped = s.prepare_request(req)

        assert "key=default_value" in prepped.url
        assert "key=session_value" not in prepped.url
