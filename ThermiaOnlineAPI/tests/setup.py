from datetime import datetime, timedelta
import os
from typing import List

from .utils import match_lists_in_any_order, parse_debug_file

from .. import Thermia
from ..api.ThermiaAPI import (
    AZURE_AUTH_AUTHORIZE_URL,
    AZURE_AUTH_CONFIRM_URL,
    AZURE_AUTH_GET_TOKEN_URL,
    AZURE_SELF_ASSERTED_URL,
    DEFAULT_REQUEST_TIMEOUT,
)
from ..const import THERMIA_CONFIG_URL
from ..model.HeatPump import ThermiaHeatPump

THERMIA_TEST_URL = "https://thermia-api-url"


def __mock_auth_requests(requests_mock):
    requests_mock.get(THERMIA_CONFIG_URL, json={"apiBaseUrl": THERMIA_TEST_URL})
    requests_mock.get(
        AZURE_AUTH_AUTHORIZE_URL,
        text='var SETTINGS = {"transId": "key=some-transaction-id-value", "csrf": "some-csrf-value"};',
    )
    requests_mock.post(AZURE_SELF_ASSERTED_URL, text="")
    requests_mock.get(
        AZURE_AUTH_CONFIRM_URL,
        json={},
    )
    requests_mock.post(
        AZURE_AUTH_GET_TOKEN_URL,
        json={
            "access_token": "some-access-token",
            "expires_on": (datetime.now() + timedelta(hours=6)).timestamp(),
            "refresh_token": "some-refresh-token",
        },
    )


def __mock_data_requests(requests_mock, test_data_file: str):
    absolute_path = os.path.dirname(os.path.abspath(__file__))
    test_data = parse_debug_file(f"{absolute_path}/debug_files/{test_data_file}")

    requests_mock.get(
        f"{THERMIA_TEST_URL}/api/v1/InstallationsInfo",
        json={"items": [{**test_data["device_data"], "id": "test-id"}]},
    )
    requests_mock.get(
        f"{THERMIA_TEST_URL}/api/v1/installations/test-id",
        json=test_data["info"],
    )
    requests_mock.get(
        f"{THERMIA_TEST_URL}/api/v1/installationstatus/test-id/status",
        json=test_data["status"],
    )
    requests_mock.get(
        f"{THERMIA_TEST_URL}/api/v1/Registers/Installations/test-id/Groups/REG_GROUP_TEMPERATURES",
        json=test_data["groups"]["REG_GROUP_TEMPERATURES"],
    )
    requests_mock.get(
        f"{THERMIA_TEST_URL}/api/v1/Registers/Installations/test-id/Groups/REG_GROUP_OPERATIONAL_STATUS",
        json=test_data["groups"]["REG_GROUP_OPERATIONAL_STATUS"],
    )
    requests_mock.get(
        f"{THERMIA_TEST_URL}/api/v1/Registers/Installations/test-id/Groups/REG_GROUP_OPERATIONAL_TIME",
        json=test_data["groups"]["REG_GROUP_OPERATIONAL_TIME"],
    )
    requests_mock.get(
        f"{THERMIA_TEST_URL}/api/v1/Registers/Installations/test-id/Groups/REG_GROUP_OPERATIONAL_OPERATION",
        json=test_data["groups"]["REG_GROUP_OPERATIONAL_OPERATION"],
    )
    requests_mock.get(
        f"{THERMIA_TEST_URL}/api/v1/Registers/Installations/test-id/Groups/REG_GROUP_HOT_WATER",
        json=test_data["groups"]["REG_GROUP_HOT_WATER"],
    )
    requests_mock.get(
        f"{THERMIA_TEST_URL}/api/v1/Registers/Installations/test-id/Groups/REG_GROUP_POOL",
        json=test_data["groups"]["REG_GROUP_POOL"],
    )
    requests_mock.get(
        f"{THERMIA_TEST_URL}/api/v1/installationprofiles/{test_data['info']['installationProfileId']}/groups",
        json=[{"name": group} for group in test_data["groups"]],
    )
    # Left unmocked for the profiles without this group, so requesting it fails
    for optional_group in (
        "REG_GROUP_HEATING_CURVE",
        "REG_GROUP_COOLING",
        "REG_GROUP_PASSIVE_COOLING",
    ):
        if optional_group in test_data["groups"]:
            requests_mock.get(
                f"{THERMIA_TEST_URL}/api/v1/Registers/Installations/test-id/Groups/{optional_group}",
                json=test_data["groups"][optional_group],
            )
    requests_mock.get(
        f"{THERMIA_TEST_URL}/api/v1/installation/test-id/events?onlyActiveAlarms=false",
        json=[],
    )

    return test_data


def setup_thermia(requests_mock, test_data_file: str):
    __mock_auth_requests(requests_mock)
    test_data = __mock_data_requests(requests_mock, test_data_file)

    thermia = Thermia("username", "password")
    assert thermia.connected == True

    return thermia, thermia.heat_pumps[0], test_data


def setup_thermia_and_perform_basic_tests(
    requests_mock,
    test_data_file: str,
    expected_model: str,
    expected_model_id: str,
    expected_available_operational_modes: List[str],
    expected_available_operational_statuses: List[str],
    expected_available_power_statuses: List[str],
    expected_is_operation_mode_read_only: bool = False,
    expected_operational_status_pid_value: int | None = None,
    expected_pool_temperature_setpoint: float | None = None,
    expected_is_pool_active: bool | None = None,
) -> ThermiaHeatPump:
    _, heat_pump, test_data = setup_thermia(requests_mock, test_data_file)

    assert (
        heat_pump.model == expected_model
    ), f"Model - expected: {expected_model}, got: {heat_pump.model}"

    assert (
        heat_pump.model_id == expected_model_id
    ), f"Model ID - expected: {expected_model_id}, got: {heat_pump.model_id}"

    assert match_lists_in_any_order(
        heat_pump.available_operation_modes,
        expected_available_operational_modes,
    ), f"Avaliable operational modes - expected: {expected_available_operational_modes}, got: {heat_pump.available_operation_modes}"

    assert (
        heat_pump.is_operation_mode_read_only == expected_is_operation_mode_read_only
    ), f"Is operation mode read only - expected: {expected_is_operation_mode_read_only}, got: {heat_pump.is_operation_mode_read_only}"

    assert match_lists_in_any_order(
        heat_pump.available_operational_statuses,
        expected_available_operational_statuses,
    ), f"Avaliable operational statuses - expected: {expected_available_operational_statuses}, got: {heat_pump.available_operational_statuses}"

    assert match_lists_in_any_order(
        heat_pump.available_power_statuses, expected_available_power_statuses
    ), f"Avaliable power statuses - expected: {expected_available_power_statuses}, got: {heat_pump.available_power_statuses}"

    assert (
        heat_pump.operational_status_pid == expected_operational_status_pid_value
    ), f"Operational status PID - expected: {expected_operational_status_pid_value}, got: {heat_pump.operational_status_pid}"

    assert (
        heat_pump.pool_temperature_setpoint == expected_pool_temperature_setpoint
    ), f"Pool temperature setpoint - expected: {expected_pool_temperature_setpoint}, got: {heat_pump.pool_temperature_setpoint}"

    assert (
        heat_pump.is_pool_active == expected_is_pool_active
    ), f"Is pool active - expected: {expected_is_pool_active}, got: {heat_pump.is_pool_active}"

    expected_last_online = test_data["info"].get("lastOnline")
    assert (
        heat_pump.last_online == expected_last_online
    ), f"Last online - expected: {expected_last_online}, got: {heat_pump.last_online}"

    expected_last_online_utc = test_data["device_data"].get("lastOnline")
    assert (
        heat_pump.last_online_utc == expected_last_online_utc
    ), f"Last online UTC - expected: {expected_last_online_utc}, got: {heat_pump.last_online_utc}"

    request_timeouts = [request.timeout for request in requests_mock.request_history]
    assert all(
        timeout == DEFAULT_REQUEST_TIMEOUT for timeout in request_timeouts
    ), f"Request timeouts - expected: {DEFAULT_REQUEST_TIMEOUT}, got: {request_timeouts}"

    return heat_pump
