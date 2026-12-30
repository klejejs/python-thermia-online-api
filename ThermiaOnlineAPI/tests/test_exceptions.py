import pytest

from .. import AuthenticationException, NetworkException, Thermia
from ..api.ThermiaAPI import AZURE_AUTH_GET_TOKEN_URL, AZURE_SELF_ASSERTED_URL
from ..exceptions.AuthenticationException import (
    AuthenticationException as AuthenticationExceptionFromModule,
)
from ..exceptions.NetworkException import (
    NetworkException as NetworkExceptionFromModule,
)
from .setup import __mock_auth_requests


def test_exceptions_are_exported_as_classes():
    assert AuthenticationException is AuthenticationExceptionFromModule
    assert NetworkException is NetworkExceptionFromModule


@pytest.mark.parametrize(
    "url, status_code, text, expected_exception",
    [
        (
            AZURE_SELF_ASSERTED_URL,
            200,
            '{"status":"400","errorCode":"AADB2C90054","message":"Wrong password"}',
            AuthenticationExceptionFromModule,
        ),
        (AZURE_SELF_ASSERTED_URL, 503, "", NetworkExceptionFromModule),
        (
            AZURE_AUTH_GET_TOKEN_URL,
            400,
            '{"error":"invalid_grant"}',
            AuthenticationExceptionFromModule,
        ),
        (AZURE_AUTH_GET_TOKEN_URL, 503, "", NetworkExceptionFromModule),
    ],
)
def test_failed_login_raises_matching_exception(
    requests_mock, url, status_code, text, expected_exception
):
    __mock_auth_requests(requests_mock)
    requests_mock.post(url, status_code=status_code, text=text)

    with pytest.raises(expected_exception):
        Thermia("username", "password")
