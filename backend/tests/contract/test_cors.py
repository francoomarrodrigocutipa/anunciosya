from httpx import AsyncClient


async def test_local_frontend_origin_can_call_api_with_credentials(
    api_client: AsyncClient,
) -> None:
    response = await api_client.options(
        "/api/v1/ads",
        headers={
            "Origin": "http://127.0.0.1:5173",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert (
        response.headers["access-control-allow-origin"]
        == "http://127.0.0.1:5173"
    )
    assert response.headers["access-control-allow-credentials"] == "true"
