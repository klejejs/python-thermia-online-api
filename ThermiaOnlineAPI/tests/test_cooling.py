import pytest

from .setup import THERMIA_TEST_URL, setup_thermia

REGISTERS_URL = f"{THERMIA_TEST_URL}/api/v1/Registers/Installations/test-id/Registers"

# From ATEC_DHP_AQ_hot_water.txt
ACTIVATE_COOLING_REGISTER_ID = 107044


def test_cooling_switch_and_operational_time(requests_mock):
    _, heat_pump, _ = setup_thermia(requests_mock, "ATEC_DHP_AQ_hot_water.txt")

    assert heat_pump.cooling_switch_state == 0
    assert heat_pump.is_cooling_switch_read_only is False
    assert heat_pump.cooling_operational_time == 312.0


def test_set_cooling_switch_state(requests_mock):
    register_write = requests_mock.post(REGISTERS_URL)
    _, heat_pump, _ = setup_thermia(requests_mock, "ATEC_DHP_AQ_hot_water.txt")

    heat_pump.set_cooling_switch_state(1)

    assert register_write.called_once
    body = register_write.last_request.json()
    assert body["registerSpecificationId"] == ACTIVATE_COOLING_REGISTER_ID
    assert body["registerValue"] == 1


# Missing group in diplomat_duo_921.txt, empty group in ncp_1024.txt
@pytest.mark.parametrize("test_data_file", ["diplomat_duo_921.txt", "ncp_1024.txt"])
def test_heat_pump_without_cooling_switch(requests_mock, test_data_file):
    register_write = requests_mock.post(REGISTERS_URL)
    _, heat_pump, _ = setup_thermia(requests_mock, test_data_file)

    heat_pump.set_cooling_switch_state(1)

    assert heat_pump.cooling_switch_state is None
    assert heat_pump.is_cooling_switch_read_only is None
    assert heat_pump.cooling_operational_time is None
    assert not register_write.called
