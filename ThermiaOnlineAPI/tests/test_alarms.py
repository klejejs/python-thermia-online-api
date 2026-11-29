import pytest

from .. import Thermia
from .setup import THERMIA_TEST_URL, __mock_auth_requests, __mock_data_requests


@pytest.mark.parametrize(
    "events_payload, expected_count, expected_titles",
    [
        (
            {
                "items": [
                    {
                        "id": 88573716,
                        "eventTitle": "Flow switch",
                        "isActiveAlarm": True,
                    },
                    {
                        "id": 88573935,
                        "eventTitle": "Flow switch",
                        "isActiveAlarm": False,
                    },
                ],
                "totalCount": 2,
            },
            1,
            ["Flow switch"],
        ),
        (
            [
                {
                    "id": 1,
                    "eventTitle": "High pressure",
                    "isActiveAlarm": True,
                },
                {
                    "id": 2,
                    "eventTitle": "Old alarm",
                    "isActiveAlarm": False,
                },
            ],
            1,
            ["High pressure"],
        ),
        ({"items": [], "totalCount": 0}, 0, []),
        ({"items": None, "totalCount": 0}, 0, []),
    ],
)
def test_active_alarms_paginated_and_list_responses(
    requests_mock, events_payload, expected_count, expected_titles
):
    __mock_auth_requests(requests_mock)
    __mock_data_requests(requests_mock, "diplomat_duo_921.txt")
    requests_mock.get(
        f"{THERMIA_TEST_URL}/api/v1/installation/test-id/events?onlyActiveAlarms=false",
        json=events_payload,
    )

    thermia = Thermia("username", "password")
    heat_pump = thermia.heat_pumps[0]

    assert heat_pump.active_alarm_count == expected_count
    assert heat_pump.active_alarms == expected_titles
