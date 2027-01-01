import pytest

from .. import Thermia
from ..exceptions.NetworkException import NetworkException
from .setup import THERMIA_TEST_URL, __mock_auth_requests, __mock_data_requests


@pytest.mark.parametrize(
    "test_data_file, setter, state_property, new_value",
    [
        ("diplomat_duo_921.txt", "set_temperature", "heat_temperature", 29),
        ("diplomat_duo_921.txt", "set_operation_mode", "operation_mode", "OFF"),
        ("ncp_1028.txt", "set_hot_water_switch_state", "hot_water_switch_state", 0),
        (
            "ncp_1028.txt",
            "set_hot_water_boost_switch_state",
            "hot_water_boost_switch_state",
            1,
        ),
        ("ncp_1029.txt", "set_pool_temperature", "pool_temperature_setpoint", 28),
        (
            "ncp_1033.txt",
            "set_passive_cooling_switch_state",
            "passive_cooling_switch_state",
            0,
        ),
        (
            "ncp_1033.txt",
            "set_cooling_supply_line_temperature",
            "cooling_supply_line_temperature_setpoint",
            20,
        ),
        (
            "ATEC_DHP_AQ_hot_water.txt",
            "set_hot_water_start_temperature",
            "hot_water_start_temperature",
            45,
        ),
        (
            "ATEC_DHP_AQ_hot_water.txt",
            "set_hot_water_stop_temperature",
            "hot_water_stop_temperature",
            58,
        ),
        (
            "ATEC_DHP_AQ_hot_water.txt",
            "set_hot_water_top_up_interval",
            "hot_water_top_up_interval",
            14,
        ),
        (
            "ATEC_DHP_AQ_hot_water.txt",
            "set_heating_curve",
            "heating_curve",
            30,
        ),
        (
            "ATEC_DHP_AQ_hot_water.txt",
            "set_heat_stop",
            "heat_stop",
            18,
        ),
        (
            "ATEC_DHP_AQ_hot_water.txt",
            "set_cooling_switch_state",
            "cooling_switch_state",
            1,
        ),
    ],
)
def test_failed_write_keeps_the_previous_state(
    requests_mock, test_data_file, setter, state_property, new_value
):
    __mock_auth_requests(requests_mock)
    __mock_data_requests(requests_mock, test_data_file)
    register_write = requests_mock.post(
        f"{THERMIA_TEST_URL}/api/v1/Registers/Installations/test-id/Registers",
        status_code=400,
    )

    heat_pump = Thermia("username", "password").heat_pumps[0]
    previous_value = getattr(heat_pump, state_property)
    assert previous_value not in (None, new_value)

    with pytest.raises(NetworkException):
        getattr(heat_pump, setter)(new_value)

    assert register_write.called_once
    assert getattr(heat_pump, state_property) == previous_value
