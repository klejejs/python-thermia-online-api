import pytest
import requests

from .. import Thermia
from ..exceptions import NetworkException
from .setup import (
    THERMIA_TEST_URL,
    __mock_auth_requests,
    __mock_data_requests,
    setup_thermia,
)

URL = f"{THERMIA_TEST_URL}/api/v1/Registers/Installations/test-id"


@pytest.mark.parametrize(
    "failed_response",
    [
        {"status_code": 500},
        {"exc": requests.exceptions.ConnectionError},
        {"exc": requests.exceptions.ReadTimeout},
        {"text": "not JSON"},
    ],
    ids=["error", "connection", "timeout", "invalid JSON"],
)
@pytest.mark.parametrize(
    "test_data_file, group, setter, value",
    [
        (
            "ncp_1033.txt",
            "REG_GROUP_PASSIVE_COOLING",
            "set_passive_cooling_switch_state",
            0,
        ),
        (
            "ncp_1033.txt",
            "REG_GROUP_PASSIVE_COOLING",
            "set_cooling_supply_line_temperature",
            20,
        ),
        ("ncp_1029.txt", "REG_GROUP_POOL", "set_pool_temperature", 28),
        (
            "ATEC_DHP_AQ_hot_water.txt",
            "REG_GROUP_HOT_WATER",
            "set_hot_water_start_temperature",
            45,
        ),
        (
            "ATEC_DHP_AQ_hot_water.txt",
            "REG_GROUP_HOT_WATER",
            "set_hot_water_stop_temperature",
            58,
        ),
        (
            "ATEC_DHP_AQ_hot_water.txt",
            "REG_GROUP_HOT_WATER",
            "set_hot_water_top_up_interval",
            14,
        ),
        (
            "ATEC_DHP_AQ_hot_water.txt",
            "REG_GROUP_HEATING_CURVE",
            "set_heating_curve",
            30,
        ),
        (
            "ATEC_DHP_AQ_hot_water.txt",
            "REG_GROUP_HEATING_CURVE",
            "set_heat_stop",
            18,
        ),
        (
            "ATEC_DHP_AQ_hot_water.txt",
            "REG_GROUP_COOLING",
            "set_cooling_switch_state",
            1,
        ),
    ],
)
def test_failed_lookup_raises(
    requests_mock, test_data_file, group, setter, value, failed_response
):
    register_write = requests_mock.post(f"{URL}/Registers")
    _, heat_pump, _ = setup_thermia(requests_mock, test_data_file)
    requests_mock.get(f"{URL}/Groups/{group}", **failed_response)

    with pytest.raises(NetworkException):
        getattr(heat_pump, setter)(value)

    assert not register_write.called


def test_invalid_json_raises_network_exception(requests_mock):
    __mock_auth_requests(requests_mock)
    __mock_data_requests(requests_mock, "ncp_1033.txt")
    requests_mock.get(
        f"{THERMIA_TEST_URL}/api/v1/installations/test-id", text="not JSON"
    )

    with pytest.raises(NetworkException):
        Thermia("username", "password").heat_pumps
