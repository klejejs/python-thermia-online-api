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
            "set_heating_curve_min",
            "heating_curve_min",
            15,
        ),
        (
            "ATEC_DHP_AQ_hot_water.txt",
            "set_heating_curve_max",
            "heating_curve_max",
            50,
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


def test_switch_can_be_changed_after_a_failed_refresh(requests_mock):
    register_write = requests_mock.post(
        f"{API_URL}/Registers/Installations/test-id/Registers"
    )
    _, heat_pump, _ = setup_thermia(requests_mock, "ncp_1033.txt")
    switch_register_id = heat_pump.get_register_indexes()["hot_water_switch"]
    requests_mock.get(
        f"{API_URL}/Registers/Installations/test-id/Groups/REG_GROUP_HOT_WATER",
        status_code=404,
    )
    requests_mock.get(
        f"{API_URL}/installation/test-id/events",
        exc=requests.exceptions.ConnectionError,
    )
    heat_pump.set_temperature(20)

    heat_pump.set_hot_water_switch_state(0)

    assert register_write.call_count == 2
    body = register_write.last_request.json()
    assert body["registerSpecificationId"] == switch_register_id
    assert body["registerValue"] == 0


@pytest.mark.parametrize("mode", ["OFF", "UNKNOWN_MODE"])
def test_refused_operation_mode_is_not_shown(requests_mock, mode):
    register_write = requests_mock.post(
        f"{API_URL}/Registers/Installations/test-id/Registers"
    )
    _, heat_pump, _ = setup_thermia(requests_mock, "ncp_1033.txt")
    requests_mock.get(
        f"{API_URL}/installations/test-id", exc=requests.exceptions.ConnectionError
    )

    heat_pump.set_operation_mode(mode)

    assert not register_write.called
    assert heat_pump.operation_mode == "AUTO"


def test_temperature_without_a_register_is_not_shown(requests_mock):
    register_write = requests_mock.post(
        f"{API_URL}/Registers/Installations/test-id/Registers"
    )
    _, heat_pump, test_data = setup_thermia(requests_mock, "ncp_1033.txt")
    requests_mock.get(
        f"{API_URL}/installationstatus/test-id/status",
        json={**test_data["status"], "heatingEffectRegisters": [None, None]},
    )
    heat_pump.update_data()
    requests_mock.get(
        f"{API_URL}/installations/test-id", exc=requests.exceptions.ConnectionError
    )

    heat_pump.set_temperature(20)

    assert not register_write.called
    assert heat_pump.heat_temperature == test_data["status"]["heatingEffect"]


def test_failed_update_data_still_raises(requests_mock):
    _, heat_pump, _ = setup_thermia(requests_mock, "ncp_1033.txt")
    requests_mock.get(
        f"{API_URL}/installations/test-id", exc=requests.exceptions.ConnectionError
    )

    with pytest.raises(requests.exceptions.ConnectionError):
        heat_pump.update_data()
