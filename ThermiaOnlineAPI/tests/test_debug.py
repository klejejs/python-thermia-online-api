import pytest

from .. import Thermia
from .setup import THERMIA_TEST_URL, __mock_auth_requests, __mock_data_requests


@pytest.mark.parametrize(
    "failing_path", ["installations/test-id", "installationstatus/test-id/status"]
)
def test_debug_works_when_a_request_fails(requests_mock, failing_path):
    __mock_auth_requests(requests_mock)
    __mock_data_requests(requests_mock, "diplomat_duo_921.txt")
    requests_mock.get(
        f"{THERMIA_TEST_URL}/api/v1/installationprofiles/1001/groups", json=[]
    )
    requests_mock.get(f"{THERMIA_TEST_URL}/api/v1/{failing_path}", status_code=400)

    debug = Thermia("username", "password").heat_pumps[0].debug()

    assert "null" in debug
    assert debug.endswith("########## DEBUG END ##########\n")
