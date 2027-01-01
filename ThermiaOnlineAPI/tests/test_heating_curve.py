import pytest

from .setup import THERMIA_TEST_URL, setup_thermia

REGISTERS_URL = f"{THERMIA_TEST_URL}/api/v1/Registers/Installations/test-id/Registers"

# From ATEC_DHP_AQ_hot_water.txt
HEAT_CURVE_REGISTER_ID = 107045
HEAT_CURVE_MIN_REGISTER_ID = 107046
HEAT_CURVE_MAX_REGISTER_ID = 107047
HEAT_STOP_ATEC_REGISTER_ID = 107051


def test_heating_curve_atec(requests_mock):
    _, heat_pump, _ = setup_thermia(requests_mock, "ATEC_DHP_AQ_hot_water.txt")

    assert heat_pump.heating_curve == 27.0
    assert heat_pump.heating_curve_min_value == 22.0
    assert heat_pump.heating_curve_max_value == 56.0
    assert heat_pump.heating_curve_step == 1.0
    assert heat_pump.is_heating_curve_read_only is False

    assert heat_pump.heating_curve_min == 10.0
    assert heat_pump.heating_curve_min_min_value == 10.0
    assert heat_pump.heating_curve_min_max_value == 50.0
    assert heat_pump.heating_curve_min_step == 1.0
    assert heat_pump.is_heating_curve_min_read_only is False

    assert heat_pump.heating_curve_max == 45.0
    assert heat_pump.heating_curve_max_min_value == 40.0
    assert heat_pump.heating_curve_max_max_value == 85.0
    assert heat_pump.heating_curve_max_step == 1.0
    assert heat_pump.is_heating_curve_max_read_only is False

    assert heat_pump.heat_stop == 16.0
    assert heat_pump.heat_stop_min_value == 0.0
    assert heat_pump.heat_stop_max_value == 40.0
    assert heat_pump.heat_stop_step == 1.0
    assert heat_pump.is_heat_stop_read_only is False


def test_heating_curve_diplomat_heat_stop_alias(requests_mock):
    register_write = requests_mock.post(REGISTERS_URL)
    _, heat_pump, test_data = setup_thermia(requests_mock, "diplomat_duo_921.txt")

    assert heat_pump.heating_curve == 30.0
    assert heat_pump.heating_curve_min == 20.0
    assert heat_pump.heating_curve_max == 40.0
    assert heat_pump.heat_stop == 15.0

    expected_register_id = next(
        reg["registerId"]
        for reg in test_data["groups"]["REG_GROUP_HEATING_CURVE"]
        if reg["registerName"] == "REG_HEATING_STOP"
    )

    heat_pump.set_heat_stop(17)

    assert register_write.called_once
    body = register_write.last_request.json()
    assert body["registerSpecificationId"] == expected_register_id
    assert body["registerValue"] == 17


@pytest.mark.parametrize(
    "setter, value, register_id",
    [
        ("set_heating_curve", 30, HEAT_CURVE_REGISTER_ID),
        ("set_heating_curve_min", 15, HEAT_CURVE_MIN_REGISTER_ID),
        ("set_heating_curve_max", 50, HEAT_CURVE_MAX_REGISTER_ID),
        ("set_heat_stop", 18, HEAT_STOP_ATEC_REGISTER_ID),
    ],
)
def test_set_heating_curve(requests_mock, setter, value, register_id):
    register_write = requests_mock.post(REGISTERS_URL)
    _, heat_pump, _ = setup_thermia(requests_mock, "ATEC_DHP_AQ_hot_water.txt")

    getattr(heat_pump, setter)(value)

    assert register_write.called_once
    body = register_write.last_request.json()
    assert body["registerSpecificationId"] == register_id
    assert body["registerValue"] == value


def test_heat_pump_without_heating_curve(requests_mock):
    register_write = requests_mock.post(REGISTERS_URL)
    _, heat_pump, _ = setup_thermia(requests_mock, "ncp_1024.txt")

    heat_pump.set_heating_curve(30)
    heat_pump.set_heating_curve_min(15)
    heat_pump.set_heating_curve_max(50)
    heat_pump.set_heat_stop(18)

    assert heat_pump.heating_curve is None
    assert heat_pump.heating_curve_min is None
    assert heat_pump.heating_curve_max is None
    assert heat_pump.heat_stop is None
    assert not register_write.called
