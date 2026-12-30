import pytest

from .. import Thermia
from ..api.ThermiaAPI import AZURE_AUTH_GET_TOKEN_URL, AZURE_SELF_ASSERTED_URL
from ..exceptions.AuthenticationException import AuthenticationException
from ..exceptions.NetworkException import NetworkException
from .setup import __mock_auth_requests


@pytest.mark.parametrize(
    "url, status_code, text, expected_exception",
    [
        (
            AZURE_SELF_ASSERTED_URL,
            200,
            '{"status":"400","errorCode":"AADB2C90054","message":"Wrong password"}',
            AuthenticationException,
        ),
        (AZURE_SELF_ASSERTED_URL, 503, "", NetworkException),
        (
            AZURE_AUTH_GET_TOKEN_URL,
            400,
            '{"error":"invalid_grant"}',
            AuthenticationException,
        ),
        (AZURE_AUTH_GET_TOKEN_URL, 401, "", AuthenticationException),
        (AZURE_AUTH_GET_TOKEN_URL, 403, "", NetworkException),
        (AZURE_AUTH_GET_TOKEN_URL, 408, "", NetworkException),
        (AZURE_AUTH_GET_TOKEN_URL, 429, "", NetworkException),
        (AZURE_AUTH_GET_TOKEN_URL, 503, "", NetworkException),
    ],
)
def test_failed_login_raises_matching_exception(
    requests_mock, url, status_code, text, expected_exception
):
    __mock_auth_requests(requests_mock)
    requests_mock.post(url, status_code=status_code, text=text)

    with pytest.raises(expected_exception):
        Thermia("username", "password")
