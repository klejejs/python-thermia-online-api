import pytest

from .. import Thermia
from .setup import (
    THERMIA_TEST_URL,
    __mock_auth_requests,
    __mock_data_requests,
    setup_thermia_and_perform_basic_tests,
)
from .utils import match_lists_in_any_order


def test_diplomat_duo_921(requests_mock):
    setup_thermia_and_perform_basic_tests(
        requests_mock,
        "diplomat_duo_921.txt",
        expected_model="Diplomat / Diplomat Duo",
        expected_model_id="DHP H/L/C 921",
        expected_available_operational_modes=[
            "OFF",
            "AUTO",
            "COMPRESSOR",
            "AUXILIARY",
            "HOT_WATER",
        ],
        expected_available_operational_statuses=[
            "COMPR",
            "BRINEPUMP",
            "RADIATORPUMP",
            "COOLING",
            "HOT_WATER",
            "HEATING",
        ],
        expected_available_power_statuses=[
            "3KW",
            "6KW",
            "9KW",
            "12KW",
            "15KW",
        ],
    )


def test_diplomat_duo_921_heating(requests_mock):
    heat_pump = setup_thermia_and_perform_basic_tests(
        requests_mock,
        "diplomat_duo_921_heating.txt",
        expected_model="Diplomat / Diplomat Duo",
        expected_model_id="DHP H/L/C 921",
        expected_available_operational_modes=[
            "OFF",
            "AUTO",
            "COMPRESSOR",
            "AUXILIARY",
            "HOT_WATER",
        ],
        expected_available_operational_statuses=[
            "COMPR",
            "BRINEPUMP",
            "RADIATORPUMP",
            "COOLING",
            "HOT_WATER",
            "HEATING",
        ],
        expected_available_power_statuses=[
            "3KW",
            "6KW",
            "9KW",
            "12KW",
            "15KW",
        ],
    )

    # Thermia Online showed these four as running for this capture
    assert match_lists_in_any_order(
        heat_pump.running_operational_statuses,
        ["COMPR", "BRINEPUMP", "RADIATORPUMP", "HEATING"],
    ), heat_pump.running_operational_statuses


def test_itec_iq(requests_mock):
    heat_pump = setup_thermia_and_perform_basic_tests(
        requests_mock,
        "iTec_IQ.txt",
        expected_model="iTec",
        expected_model_id="IQ",
        expected_available_operational_modes=[
            "OFF",
            "AUTO",
            "COMPRESSOR",
            "AUXILIARY",
            "HOT_WATER",
        ],
        expected_available_operational_statuses=[
            "COMPR",
            "RADIATORPUMP",
            "HOT_WATER",
            "HEATING",
            "DEFROST",
            "POOL",
            "COOLING",
        ],
        expected_available_power_statuses=[],
        expected_operational_status_pid_value=50,
    )

    assert heat_pump.return_line_temperature == 24.0


def test_itec_xtr(requests_mock):
    setup_thermia_and_perform_basic_tests(
        requests_mock,
        "iTec_XTR.txt",
        expected_model="iTec",
        expected_model_id="IQ",
        expected_available_operational_modes=[
            "OFF",
            "AUTO",
            "COMPRESSOR",
            "AUXILIARY",
            "HOT_WATER",
        ],
        expected_available_operational_statuses=[
            "COMPR",
            "RADIATORPUMP",
            "HOT_WATER",
            "HEATING",
            "DEFROST",
            "POOL",
            "COOLING",
        ],
        expected_available_power_statuses=[],
        expected_operational_status_pid_value=0,
    )


def test_ncp_1024(requests_mock):
    setup_thermia_and_perform_basic_tests(
        requests_mock,
        "ncp_1024.txt",
        expected_model="NCP 1024",
        expected_model_id="NCP 1024",
        expected_available_operational_modes=["OFF", "AUX_HEATER_ONLY", "AUTO"],
        expected_is_operation_mode_read_only=True,
        expected_available_operational_statuses=[
            "STATUS_MANUAL",
            "STATUS_DEFROST",
            "STATUS_HOTWATER",
            "STATUS_HEAT",
            "STATUS_COOL",
            "STATUS_POOL",
            "STATUS_LEGIONELLA",
            "STATUS_PASSIVE_COOL",
            "STATUS_STANDBY",
            "STATUS_NO_DEMAND",
            "OPERATION_MODE_OFF",
        ],
        expected_available_power_statuses=[],
    )


def test_ncp_1028(requests_mock):
    setup_thermia_and_perform_basic_tests(
        requests_mock,
        "ncp_1028.txt",
        expected_model="NCP 1028",
        expected_model_id="NCP 1028",
        expected_available_operational_modes=["OFF", "AUX_HEATER_ONLY", "AUTO"],
        expected_is_operation_mode_read_only=True,
        expected_available_operational_statuses=[
            "STATUS_MANUAL",
            "STATUS_DEFROST",
            "STATUS_HOTWATER",
            "STATUS_HEAT",
            "STATUS_COOL",
            "STATUS_POOL",
            "STATUS_LEGIONELLA",
            "STATUS_PASSIVE_COOL",
            "STATUS_STANDBY",
            "STATUS_NO_DEMAND",
            "OPERATION_MODE_OFF",
        ],
        expected_available_power_statuses=[],
    )


def test_ncp_1029(requests_mock):
    setup_thermia_and_perform_basic_tests(
        requests_mock,
        "ncp_1029.txt",
        expected_model="NCP 1029",
        expected_model_id="NCP 1029",
        expected_available_operational_modes=["OFF", "AUX_HEATER_ONLY", "AUTO"],
        expected_is_operation_mode_read_only=True,
        expected_available_operational_statuses=[
            "STATUS_MANUAL",
            "STATUS_DEFROST",
            "STATUS_HOTWATER",
            "STATUS_HEAT",
            "STATUS_COOL",
            "STATUS_POOL",
            "STATUS_LEGIONELLA",
            "STATUS_PASSIVE_COOL",
            "STATUS_STANDBY",
            "STATUS_NO_DEMAND",
            "OPERATION_MODE_OFF",
        ],
        expected_available_power_statuses=[],
        expected_pool_temperature_setpoint=30.0,
        expected_is_pool_active=True,
    )


def test_ncp_1033(requests_mock):
    heat_pump = setup_thermia_and_perform_basic_tests(
        requests_mock,
        "ncp_1033.txt",
        expected_model="NCP 1033",
        expected_model_id="NCP 1033",
        expected_available_operational_modes=["AUX_HEATER_ONLY", "AUTO"],
        expected_is_operation_mode_read_only=False,
        expected_available_operational_statuses=[
            "STATUS_MANUAL",
            "STATUS_DEFROST",
            "STATUS_HOTWATER",
            "STATUS_HEAT",
            "STATUS_COOL",
            "STATUS_POOL",
            "STATUS_LEGIONELLA",
            "STATUS_PASSIVE_COOL",
            "STATUS_STANDBY",
            "STATUS_NO_DEMAND",
            "OPERATION_MODE_OFF",
        ],
        expected_available_power_statuses=[],
    )

    assert heat_pump.running_operational_statuses == ["STATUS_HOTWATER"]
    assert heat_pump.hot_water_switch_state == 1
    assert heat_pump.hot_water_boost_switch_state == 1


def test_atec_dhp_aq(requests_mock):
    heat_pump = setup_thermia_and_perform_basic_tests(
        requests_mock,
        "ATEC_DHP_AQ.txt",
        expected_model="ATEC",
        expected_model_id="DHP AQ",
        expected_available_operational_modes=[
            "OFF",
            "AUTO",
            "COMPRESSOR",
            "AUXILIARY",
            "HOT_WATER",
        ],
        expected_available_operational_statuses=[
            "COMPR",
            "RADIATORPUMP",
            "COOLING",
            "HOT_WATER",
            "HEATING",
            "DEFROST",
            "POOL",
        ],
        expected_available_power_statuses=[],
    )

    assert heat_pump.return_line_temperature == 29.0
    assert heat_pump.cooling_operational_time == 17.0


@pytest.mark.parametrize(
    "property_name, register_name",
    [
        ("supply_line_temperature", "REG_SUPPLY_LINE"),
        ("supply_line_temperature", "REG_OPER_DATA_SUPPLY_MA_SA"),
        ("desired_supply_line_temperature", "REG_DESIRED_SUPPLY_LINE"),
        ("desired_supply_line_temperature", "REG_DESIRED_SUPPLY_LINE_TEMP"),
        ("desired_supply_line_temperature", "REG_DESIRED_SYS_SUPPLY_LINE_TEMP"),
        ("return_line_temperature", "REG_RETURN_LINE"),
        ("return_line_temperature", "REG_OPER_DATA_RETURN"),
        ("return_line_temperature", "REG_OPER_DATA_RETURN_MA_SA"),
    ],
)
def test_line_temperatures_can_be_zero(requests_mock, property_name, register_name):
    __mock_auth_requests(requests_mock)
    test_data = __mock_data_requests(requests_mock, "ATEC_DHP_AQ.txt")
    register = {
        **test_data["groups"]["REG_GROUP_TEMPERATURES"][0],
        "registerName": register_name,
        "registerValue": 0.0,
    }
    requests_mock.get(
        f"{THERMIA_TEST_URL}/api/v1/Registers/Installations/test-id/Groups/REG_GROUP_TEMPERATURES",
        json=[register],
    )

    heat_pump = Thermia("username", "password").heat_pumps[0]

    assert getattr(heat_pump, property_name) == 0.0
