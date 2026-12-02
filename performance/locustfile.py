"""Locust load test for the Restful-Booker public sandbox."""

from __future__ import annotations

from locust import HttpUser, between, task


class BookingUser(HttpUser):
    """Simulates a read-heavy visitor browsing bookings."""

    host = "https://restful-booker.herokuapp.com"
    wait_time = between(1, 2)

    @task(3)
    def list_bookings(self) -> None:
        with self.client.get(
            "/booking", name="GET /booking", catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Unexpected status {response.status_code}")

    @task(1)
    def health_check(self) -> None:
        # Restful-Booker's /ping returns 201 Created when healthy.
        with self.client.get(
            "/ping", name="GET /ping", catch_response=True
        ) as response:
            if response.status_code == 201:
                response.success()
            else:
                response.failure(f"Unexpected status {response.status_code}")