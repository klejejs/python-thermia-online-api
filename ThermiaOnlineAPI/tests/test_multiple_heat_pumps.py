import os

import pytest

from .. import Thermia
from .setup import THERMIA_TEST_URL, __mock_auth_requests
from .utils import parse_debug_file

HEAT_PUMP_FILES = {"1": "diplomat_duo_921.txt", "2": "ATEC_DHP_AQ.txt"}


def load_debug_file(file_name):
    tests_path = os.path.dirname(os.path.abspath(__file__))
    return parse_debug_file(f"{tests_path}/debug_files/{file_name}")


def mock_heat_pump_requests(requests_mock, device_id, data):
    api_url = f"{THERMIA_TEST_URL}/api/v1"
    registers_url = f"{api_url}/Registers/Installations/{device_id}"

    requests_mock.get(f"{api_url}/installations/{device_id}", json=data["info"])
    requests_mock.get(
        f"{api_url}/installationstatus/{device_id}/status", json=data["status"]
    )
    requests_mock.get(f"{api_url}/installation/{device_id}/events", json=[])
    requests_mock.get(
        f"{api_url}/installationprofiles/{data['info']['installationProfileId']}/groups",
        json=[{"name": group} for group in data["groups"]],
    )
    for group in [
        "REG_GROUP_TEMPERATURES",
        "REG_GROUP_OPERATIONAL_STATUS",
        "REG_GROUP_OPERATIONAL_TIME",
        "REG_GROUP_OPERATIONAL_OPERATION",
        "REG_GROUP_HOT_WATER",
        "REG_GROUP_POOL",
    ]:
        requests_mock.get(
            f"{registers_url}/Groups/{group}", json=data["groups"].get(group, [])
        )
    for optional_group in (
        "REG_GROUP_HEATING_CURVE",
        "REG_GROUP_COOLING",
        "REG_GROUP_PASSIVE_COOLING",
    ):
        if optional_group in data["groups"]:
            requests_mock.get(
                f"{registers_url}/Groups/{optional_group}",
                json=data["groups"][optional_group],
            )

    return requests_mock.post(f"{registers_url}/Registers")


@pytest.fixture
def two_heat_pumps(requests_mock):
    data = {id: load_debug_file(name) for id, name in HEAT_PUMP_FILES.items()}

    __mock_auth_requests(requests_mock)
    requests_mock.get(
        f"{THERMIA_TEST_URL}/api/v1/InstallationsInfo",
        json={"items": [{**d["device_data"], "id": id} for id, d in data.items()]},
    )
    register_writes = {
        id: mock_heat_pump_requests(requests_mock, id, d) for id, d in data.items()
    }

    heat_pumps = Thermia("username", "password").heat_pumps
    assert [heat_pump.id for heat_pump in heat_pumps] == list(HEAT_PUMP_FILES)

    return [
        (heat_pump, data[heat_pump.id], register_writes[heat_pump.id])
        for heat_pump in heat_pumps
    ]


def get_operation_mode_register_id(data):
    return next(
        register["registerId"]
        for register in data["groups"]["REG_GROUP_OPERATIONAL_OPERATION"]
        if register["registerName"] == "REG_OPERATIONMODE"
    )


def test_heat_pumps_write_to_their_own_registers(two_heat_pumps):
    temperature_registers = []
    operation_mode_registers = []

    for heat_pump, data, register_writes in two_heat_pumps:
        temperature_register = data["status"]["heatingEffectRegisters"][1]
        operation_mode_register = get_operation_mode_register_id(data)
        temperature_registers.append(temperature_register)
        operation_mode_registers.append(operation_mode_register)

        heat_pump.set_temperature(21)
        assert (
            register_writes.last_request.json()["registerSpecificationId"]
            == temperature_register
        )

        heat_pump.set_operation_mode("AUTO")
        assert (
            register_writes.last_request.json()["registerSpecificationId"]
            == operation_mode_register
        )

    # The test only proves something if the heat pumps use different registers
    assert len(set(temperature_registers)) == 2
    assert len(set(operation_mode_registers)) == 2


def test_heat_pump_keeps_its_temperature_limits(two_heat_pumps):
    # Only the Diplomat reports limits for its target temperature
    diplomat = two_heat_pumps[0][0]

    assert diplomat.heat_min_temperature_value == 10.0
    assert diplomat.heat_max_temperature_value == 30.0
