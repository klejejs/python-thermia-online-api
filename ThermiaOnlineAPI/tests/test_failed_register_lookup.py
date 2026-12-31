import pytest

from ..exceptions import NetworkException
from .setup import THERMIA_TEST_URL, setup_thermia

URL = f"{THERMIA_TEST_URL}/api/v1/Registers/Installations/test-id"


@pytest.mark.parametrize(
    "test_data_file, group, setter, value",
    [
        (
            "ncp_1033.txt",
            "REG_GROUP_PASSIVE_COOLING",
            "set_passive_cooling_switch_state",
            0,
        ),
        (
            "ncp_1033.txt",
            "REG_GROUP_PASSIVE_COOLING",
            "set_cooling_supply_line_temperature",
            20,
        ),
        ("ncp_1029.txt", "REG_GROUP_POOL", "set_pool_temperature", 28),
    ],
)
def test_failed_lookup_raises(requests_mock, test_data_file, group, setter, value):
    register_write = requests_mock.post(f"{URL}/Registers")
    _, heat_pump, _ = setup_thermia(requests_mock, test_data_file)
    requests_mock.get(f"{URL}/Groups/{group}", status_code=500)

    with pytest.raises(NetworkException):
        getattr(heat_pump, setter)(value)

    assert not register_write.called
