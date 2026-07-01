"""Input validation tests — verify API rejects absurd values."""

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


class TestInputValidation:
    @pytest.mark.asyncio
    async def test_rejects_basic_above_cap(self, client):
        """monthly_basic above ₹1 Cr should be rejected (422)."""
        resp = await client.post(
            "/v1/calculate",
            json={
                "monthly_basic": 20_000_000,  # ₹2 Cr — absurd
                "monthly_hra": 18_000,
                "monthly_special_allowance": 22_000,
                "city_type": "metro",
            },
        )
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_rejects_negative_basic(self, client):
        """Negative basic salary should be rejected."""
        resp = await client.post(
            "/v1/calculate",
            json={
                "monthly_basic": -10_000,
                "monthly_hra": 18_000,
                "monthly_special_allowance": 22_000,
                "city_type": "metro",
            },
        )
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_rejects_80c_above_cap(self, client):
        """80C investment above ₹1.5L statutory cap should be rejected."""
        resp = await client.post(
            "/v1/calculate",
            json={
                "monthly_basic": 45_000,
                "monthly_hra": 18_000,
                "monthly_special_allowance": 22_000,
                "city_type": "metro",
                "existing_80c_investment": 2_000_000,
            },
        )
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_rejects_invalid_city_type(self, client):
        """city_type must be 'metro' or 'non_metro'."""
        resp = await client.post(
            "/v1/calculate",
            json={
                "monthly_basic": 45_000,
                "monthly_hra": 18_000,
                "monthly_special_allowance": 22_000,
                "city_type": "rural",
            },
        )
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_valid_request_accepted(self, client):
        """Normal, valid request should succeed."""
        resp = await client.post(
            "/v1/calculate",
            json={
                "monthly_basic": 45_000,
                "monthly_hra": 18_000,
                "monthly_special_allowance": 22_000,
                "city_type": "metro",
                "rent_paid_monthly": 15_000,
                "existing_80c_investment": 50_000,
                "existing_80d_investment": 0,
            },
        )
        assert resp.status_code == 200
