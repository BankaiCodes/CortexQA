"""REST API and Pydantic contract tests for Restful-Booker."""

from __future__ import annotations

import os
from collections.abc import Iterator
from datetime import date
from typing import Any

import pytest
import requests
from pydantic import BaseModel, ConfigDict

BASE_URL = os.getenv(
    "BOOKER_BASE_URL", "https://restful-booker.herokuapp.com"
)
# Public sandbox credentials; override via env vars if they ever change.
USERNAME = os.getenv("BOOKER_USERNAME", "admin")
PASSWORD = os.getenv("BOOKER_PASSWORD", "password123")
REQUEST_TIMEOUT_S = 15

pytestmark = pytest.mark.api


# --------------------------------------------------------------------------
# Pydantic contract models
# --------------------------------------------------------------------------
class StrictModel(BaseModel):
    """Reject unexpected fields so contract drift fails loudly."""

    model_config = ConfigDict(extra="forbid")


class AuthResponse(StrictModel):
    token: str


class BookingDates(StrictModel):
    checkin: date
    checkout: date


class Booking(StrictModel):
    firstname: str
    lastname: str
    totalprice: int
    depositpaid: bool
    bookingdates: BookingDates
    additionalneeds: str | None = None


class CreateBookingResponse(StrictModel):
    bookingid: int
    booking: Booking


# --------------------------------------------------------------------------
# Helpers and fixtures
# --------------------------------------------------------------------------
def _url(path: str) -> str:
    return f"{BASE_URL}{path}"


@pytest.fixture(scope="module")
def api() -> Iterator[requests.Session]:
    with requests.Session() as session:
        session.headers.update(
            {
                "Content-Type": "application/json",
                "Accept": "application/json",
            }
        )
        yield session


def _request_token(api: requests.Session) -> requests.Response:
    return api.post(
        _url("/auth"),
        json={"username": USERNAME, "password": PASSWORD},
        timeout=REQUEST_TIMEOUT_S,
    )


@pytest.fixture(scope="module")
def auth_token(api: requests.Session) -> str:
    response = _request_token(api)
    assert response.status_code == 200, response.text
    return AuthResponse.model_validate(response.json()).token


@pytest.fixture
def booking_payload() -> dict[str, Any]:
    return {
        "firstname": "Cortex",
        "lastname": "Tester",
        "totalprice": 150,
        "depositpaid": True,
        "bookingdates": {"checkin": "2026-12-10", "checkout": "2026-12-15"},
        "additionalneeds": "Breakfast",
    }


@pytest.fixture
def created_booking(
    api: requests.Session,
    auth_token: str,
    booking_payload: dict[str, Any],
) -> Iterator[CreateBookingResponse]:
    """Create a booking and clean it up afterwards (best effort)."""
    response = api.post(
        _url("/booking"), json=booking_payload, timeout=REQUEST_TIMEOUT_S
    )
    assert response.status_code == 200, response.text
    created = CreateBookingResponse.model_validate(response.json())

    yield created

    # The delete test may already have removed it, so don't assert here.
    api.delete(
        _url(f"/booking/{created.bookingid}"),
        cookies={"token": auth_token},
        timeout=REQUEST_TIMEOUT_S,
    )


# --------------------------------------------------------------------------
# Tests
# --------------------------------------------------------------------------
def test_auth_returns_token(api: requests.Session) -> None:
    response = _request_token(api)

    assert response.status_code == 200, response.text
    # Bad credentials still return 200 with {"reason": ...}; the strict
    # model rejects that shape, so this also catches a silent auth failure.
    auth = AuthResponse.model_validate(response.json())
    assert auth.token


def test_create_booking_matches_contract(
    created_booking: CreateBookingResponse,
    booking_payload: dict[str, Any],
) -> None:
    assert created_booking.bookingid > 0
    assert created_booking.booking.model_dump(mode="json") == booking_payload


def test_get_booking_returns_created_data(
    api: requests.Session,
    created_booking: CreateBookingResponse,
    booking_payload: dict[str, Any],
) -> None:
    response = api.get(
        _url(f"/booking/{created_booking.bookingid}"),
        timeout=REQUEST_TIMEOUT_S,
    )

    assert response.status_code == 200, response.text
    fetched = Booking.model_validate(response.json())
    assert fetched.model_dump(mode="json") == booking_payload


def test_delete_booking_returns_201(
    api: requests.Session,
    auth_token: str,
    created_booking: CreateBookingResponse,
) -> None:
    booking_url = _url(f"/booking/{created_booking.bookingid}")

    response = api.delete(
        booking_url,
        cookies={"token": auth_token},
        timeout=REQUEST_TIMEOUT_S,
    )
    assert response.status_code == 201, response.text

    follow_up = api.get(booking_url, timeout=REQUEST_TIMEOUT_S)
    assert follow_up.status_code == 404