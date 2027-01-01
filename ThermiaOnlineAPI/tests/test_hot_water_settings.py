import pytest

from .setup import THERMIA_TEST_URL, setup_thermia

REGISTERS_URL = f"{THERMIA_TEST_URL}/api/v1/Registers/Installations/test-id/Registers"

# From ATEC_DHP_AQ_hot_water.txt
HOT_WATER_START_REGISTER_ID = 107061
HOT_WATER_STOP_REGISTER_ID = 114187
HOT_WATER_TOP_UP_INTERVAL_REGISTER_ID = 107063


def test_hot_water_settings(requests_mock):
    _, heat_pump, _ = setup_thermia(requests_mock, "ATEC_DHP_AQ_hot_water.txt")

    assert heat_pump.hot_water_start_temperature == 47.0
    assert heat_pump.hot_water_start_min_temperature_value == 30.0
    assert heat_pump.hot_water_start_max_temperature_value == 55.0
    assert heat_pump.hot_water_start_temperature_step == 1.0
    assert heat_pump.is_hot_water_start_temperature_read_only is False

    assert heat_pump.hot_water_stop_temperature == 52.0
    assert heat_pump.hot_water_stop_min_temperature_value == 48.0
    assert heat_pump.hot_water_stop_max_temperature_value == 65.0
    assert heat_pump.hot_water_stop_temperature_step == 1.0
    assert heat_pump.is_hot_water_stop_temperature_read_only is False

    assert heat_pump.hot_water_top_up_interval == 0.0
    assert heat_pump.hot_water_top_up_interval_min_value == 0.0
    assert heat_pump.hot_water_top_up_interval_max_value == 90.0
    assert heat_pump.hot_water_top_up_interval_step == 1.0
    assert heat_pump.is_hot_water_top_up_interval_read_only is False


def test_diplomat_hot_water_top_up_interval(requests_mock):
    _, heat_pump, _ = setup_thermia(requests_mock, "diplomat_duo_921_heating.txt")

    assert heat_pump.hot_water_start_temperature is None
    assert heat_pump.hot_water_stop_temperature is None
    assert heat_pump.hot_water_top_up_interval == 7.0
    assert heat_pump.hot_water_top_up_interval_min_value == 1.0
    assert heat_pump.hot_water_top_up_interval_max_value == 90.0
    assert heat_pump.hot_water_top_up_interval_step == 1.0
    assert heat_pump.is_hot_water_top_up_interval_read_only is False


@pytest.mark.parametrize(
    "setter, value, register_id",
    [
        ("set_hot_water_start_temperature", 45, HOT_WATER_START_REGISTER_ID),
        ("set_hot_water_stop_temperature", 58, HOT_WATER_STOP_REGISTER_ID),
        ("set_hot_water_top_up_interval", 14, HOT_WATER_TOP_UP_INTERVAL_REGISTER_ID),
    ],
)
def test_set_hot_water_settings(requests_mock, setter, value, register_id):
    register_write = requests_mock.post(REGISTERS_URL)
    _, heat_pump, _ = setup_thermia(requests_mock, "ATEC_DHP_AQ_hot_water.txt")

    getattr(heat_pump, setter)(value)

    assert register_write.called_once
    body = register_write.last_request.json()
    assert body["registerSpecificationId"] == register_id
    assert body["registerValue"] == value


@pytest.mark.parametrize("test_data_file", ["ncp_1024.txt", "iTec_IQ.txt"])
def test_heat_pump_without_hot_water_settings(requests_mock, test_data_file):
    register_write = requests_mock.post(REGISTERS_URL)
    _, heat_pump, _ = setup_thermia(requests_mock, test_data_file)

    heat_pump.set_hot_water_start_temperature(45)
    heat_pump.set_hot_water_stop_temperature(58)
    heat_pump.set_hot_water_top_up_interval(14)

    assert heat_pump.hot_water_start_temperature is None
    assert heat_pump.hot_water_stop_temperature is None
    assert heat_pump.hot_water_top_up_interval is None
    assert not register_write.called
