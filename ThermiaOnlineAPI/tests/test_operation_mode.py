import pytest

from . import setup
from .setup import THERMIA_TEST_URL, setup_thermia

REGISTERS_URL = f"{THERMIA_TEST_URL}/api/v1/Registers/Installations/test-id/Registers"

# ncp_1033.txt has REG_OPERATIONMODE in two groups, each with its own register ID
WRITABLE_REGISTER_ID = 115715


@pytest.mark.parametrize("mode, value", [("AUX_HEATER_ONLY", 2), ("AUTO", 3)])
def test_operation_mode_is_written_to_the_writable_register(requests_mock, mode, value):
    register_write = requests_mock.post(REGISTERS_URL)
    _, heat_pump, _ = setup_thermia(requests_mock, "ncp_1033.txt")

    heat_pump.set_operation_mode(mode)

    assert register_write.called_once
    body = register_write.last_request.json()
    assert body["registerSpecificationId"] == WRITABLE_REGISTER_ID
    assert body["registerValue"] == value


def test_mode_that_can_not_be_selected_is_not_sent(requests_mock):
    register_write = requests_mock.post(REGISTERS_URL)
    _, heat_pump, _ = setup_thermia(requests_mock, "ncp_1033.txt")

    heat_pump.set_operation_mode("OFF")

    assert not register_write.called


# OFF can not be selected on either, but only ncp_1033.txt has a writable register
@pytest.mark.parametrize(
    "test_data_file, is_off_available",
    [("ncp_1024.txt", True), ("ncp_1033.txt", False)],
)
def test_heat_pump_that_is_off(
    requests_mock, monkeypatch, test_data_file, is_off_available
):
    parse_debug_file = setup.parse_debug_file

    def parse_with_heat_pump_off(path):
        data = parse_debug_file(path)
        for registers in data["groups"].values():
            for register in registers:
                if register["registerName"] == "REG_OPERATIONMODE":
                    register["registerValue"] = 1.0
        return data

    monkeypatch.setattr(setup, "parse_debug_file", parse_with_heat_pump_off)
    _, heat_pump, _ = setup_thermia(requests_mock, test_data_file)

    assert heat_pump.operation_mode == "OFF"
    assert ("OFF" in heat_pump.available_operation_modes) == is_off_available
