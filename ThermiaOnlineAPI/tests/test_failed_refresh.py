import pytest
import requests

from .setup import THERMIA_TEST_URL, setup_thermia

API_URL = f"{THERMIA_TEST_URL}/api/v1"


# The first and the last request of a refresh. The requests before the last one
# answer with the old values.
@pytest.mark.parametrize(
    "failing_path",
    ["installations/test-id", "installation/test-id/events"],
    ids=["first", "last"],
)
@pytest.mark.parametrize(
    "failed_response",
    [{"exc": requests.exceptions.ConnectionError}, {"text": "not JSON"}],
    ids=["connection", "invalid JSON"],
)
@pytest.mark.parametrize(
    "test_data_file, setter, state_property, new_value",
    [
        ("ncp_1033.txt", "set_temperature", "heat_temperature", 20),
        ("ncp_1033.txt", "set_operation_mode", "operation_mode", "AUX_HEATER_ONLY"),
        ("ncp_1033.txt", "set_hot_water_switch_state", "hot_water_switch_state", 0),
        (
            "ncp_1033.txt",
            "set_hot_water_boost_switch_state",
            "hot_water_boost_switch_state",
            0,
        ),
        ("iTec_XTR.txt", "set_hot_water_mode", "hot_water_mode", "AWAY"),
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
    ],
)
def test_change_is_kept_when_the_refresh_after_it_fails(
    requests_mock,
    caplog,
    test_data_file,
    setter,
    state_property,
    new_value,
    failed_response,
    failing_path,
):
    register_write = requests_mock.post(
        f"{API_URL}/Registers/Installations/test-id/Registers"
    )
    _, heat_pump, _ = setup_thermia(requests_mock, test_data_file)
    assert getattr(heat_pump, state_property) not in (None, new_value)
    requests_mock.get(f"{API_URL}/{failing_path}", **failed_response)

    getattr(heat_pump, setter)(new_value)

    assert register_write.called_once
    assert getattr(heat_pump, state_property) == new_value
    assert "Reading the heat pump again after a change failed" in caplog.text


def test_failed_update_data_still_raises(requests_mock):
    _, heat_pump, _ = setup_thermia(requests_mock, "ncp_1033.txt")
    requests_mock.get(
        f"{API_URL}/installations/test-id", exc=requests.exceptions.ConnectionError
    )

    with pytest.raises(requests.exceptions.ConnectionError):
        heat_pump.update_data()
