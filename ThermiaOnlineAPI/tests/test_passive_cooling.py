import pytest

from .setup import THERMIA_TEST_URL, setup_thermia

REGISTERS_URL = f"{THERMIA_TEST_URL}/api/v1/Registers/Installations/test-id/Registers"

# From the ncp_1033.txt fixture
PASSIVE_COOLING_SWITCH_REGISTER_ID = 116094
COOLING_SUPPLY_REGISTER_ID = 115719


def test_passive_cooling(requests_mock):
    _, heat_pump, _ = setup_thermia(requests_mock, "ncp_1033.txt")

    assert heat_pump.passive_cooling_switch_state == 1
    assert heat_pump.cooling_supply_line_temperature_setpoint == 18.0
    assert heat_pump.cooling_supply_line_min_temperature_value == 18.0
    assert heat_pump.cooling_supply_line_max_temperature_value == 25.0
    assert heat_pump.cooling_supply_line_temperature_step == 1.0
    assert heat_pump.is_cooling_supply_line_temperature_read_only is False


@pytest.mark.parametrize(
    "setter, value, register_id",
    [
        ("set_passive_cooling_switch_state", 0, PASSIVE_COOLING_SWITCH_REGISTER_ID),
        ("set_cooling_supply_line_temperature", 20, COOLING_SUPPLY_REGISTER_ID),
    ],
)
def test_set_passive_cooling(requests_mock, setter, value, register_id):
    register_write = requests_mock.post(REGISTERS_URL)
    _, heat_pump, _ = setup_thermia(requests_mock, "ncp_1033.txt")

    getattr(heat_pump, setter)(value)

    assert register_write.called_once
    body = register_write.last_request.json()
    assert body["registerSpecificationId"] == register_id
    assert body["registerValue"] == value


# The group is empty in the first profile and missing from the second
@pytest.mark.parametrize("test_data_file", ["ncp_1024.txt", "iTec_IQ.txt"])
def test_heat_pump_without_passive_cooling(requests_mock, test_data_file):
    register_write = requests_mock.post(REGISTERS_URL)
    _, heat_pump, _ = setup_thermia(requests_mock, test_data_file)

    heat_pump.set_passive_cooling_switch_state(1)
    heat_pump.set_cooling_supply_line_temperature(20)

    assert heat_pump.passive_cooling_switch_state is None
    assert heat_pump.cooling_supply_line_temperature_setpoint is None
    assert heat_pump.cooling_supply_line_min_temperature_value is None
    assert heat_pump.cooling_supply_line_max_temperature_value is None
    assert heat_pump.cooling_supply_line_temperature_step is None
    assert heat_pump.is_cooling_supply_line_temperature_read_only is None
    assert not register_write.called


def test_available_register_groups_are_fetched_once(requests_mock):
    _, heat_pump, _ = setup_thermia(requests_mock, "ncp_1033.txt")

    heat_pump.update_data()

    group_requests = [
        request
        for request in requests_mock.request_history
        if request.path.endswith("/installationprofiles/1033/groups")
    ]
    assert len(group_requests) == 1
