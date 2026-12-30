from .. import AuthenticationException, NetworkException
from ..exceptions.AuthenticationException import (
    AuthenticationException as AuthenticationExceptionFromModule,
)
from ..exceptions.NetworkException import (
    NetworkException as NetworkExceptionFromModule,
)


def test_exceptions_are_exported_as_classes():
    assert AuthenticationException is AuthenticationExceptionFromModule
    assert NetworkException is NetworkExceptionFromModule
