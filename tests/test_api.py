import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_health(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_calculate_and_explain_flow(client):
    calc = await client.post(
        "/v1/calculate",
        json={
            "monthly_basic": 45000,
            "monthly_hra": 18000,
            "monthly_special_allowance": 22000,
            "city_type": "metro",
            "rent_paid_monthly": 15000,
            "existing_80c_investment": 50000,
            "existing_80d_investment": 0,
        },
    )
    assert calc.status_code == 200
    body = calc.json()
    assert body["calculation_id"] > 0
    assert body["recommendation"] in ("old_regime", "new_regime")
    assert body["hra_exemption_applied"] == 126_000

    explain = await client.post(
        "/v1/explain",
        json={
            "calculation_id": body["calculation_id"],
            "question": "Why is my HRA exemption not the full rent I pay?",
        },
    )
    assert explain.status_code == 200
    answer = explain.json()
    assert len(answer["answer"]) > 20
    assert len(answer["cited_sections"]) >= 1
