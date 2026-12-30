import pytest

from .. import Thermia
from ..exceptions.NetworkException import NetworkException
from .setup import THERMIA_TEST_URL, __mock_auth_requests, __mock_data_requests

HOT_WATER_MODE_REGISTER_ID = 114185


def setup_heat_pump(requests_mock, test_data_file, write_status_code=200):
    __mock_auth_requests(requests_mock)
    __mock_data_requests(requests_mock, test_data_file)
    register_write = requests_mock.post(
        f"{THERMIA_TEST_URL}/api/v1/Registers/Installations/test-id/Registers",
        status_code=write_status_code,
    )

    return Thermia("username", "password").heat_pumps[0], register_write


def test_hot_water_mode(requests_mock):
    heat_pump, _ = setup_heat_pump(requests_mock, "iTec_XTR.txt")

    assert heat_pump.hot_water_mode == "COMFORT"
    assert heat_pump.available_hot_water_modes == ["COMFORT", "ECONOMY", "AWAY"]


@pytest.mark.parametrize("mode, value", [("COMFORT", 0), ("ECONOMY", 1), ("AWAY", 2)])
def test_set_hot_water_mode(requests_mock, mode, value):
    heat_pump, register_write = setup_heat_pump(requests_mock, "iTec_XTR.txt")

    heat_pump.set_hot_water_mode(mode)

    assert register_write.called_once
    body = register_write.last_request.json()
    assert body["registerSpecificationId"] == HOT_WATER_MODE_REGISTER_ID
    assert body["registerValue"] == value


def test_failed_write_keeps_the_previous_hot_water_mode(requests_mock):
    heat_pump, _ = setup_heat_pump(requests_mock, "iTec_XTR.txt", 400)

    with pytest.raises(NetworkException):
        heat_pump.set_hot_water_mode("AWAY")

    assert heat_pump.hot_water_mode == "COMFORT"


def test_unknown_hot_water_mode_is_not_sent(requests_mock):
    heat_pump, register_write = setup_heat_pump(requests_mock, "iTec_XTR.txt")

    heat_pump.set_hot_water_mode("OFF")

    assert not register_write.called


def test_heat_pump_without_hot_water_mode(requests_mock):
    heat_pump, register_write = setup_heat_pump(requests_mock, "iTec_IQ.txt")

    heat_pump.set_hot_water_mode("COMFORT")

    assert heat_pump.hot_water_mode is None
    assert heat_pump.available_hot_water_modes == []
    assert not register_write.called
