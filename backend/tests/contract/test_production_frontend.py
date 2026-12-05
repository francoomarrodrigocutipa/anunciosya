from pathlib import Path

from httpx import ASGITransport, AsyncClient

from app.core.config import Settings
from app.main import create_app


async def test_production_serves_assets_and_spa_without_hiding_missing_api(
    tmp_path: Path,
) -> None:
    static_dir = tmp_path / "static"
    assets_dir = static_dir / "assets"
    assets_dir.mkdir(parents=True)
    (static_dir / "index.html").write_text(
        "<html><body>AnunciosYa producción</body></html>",
        encoding="utf-8",
    )
    (assets_dir / "app.js").write_text(
        "console.log('AnunciosYa');",
        encoding="utf-8",
    )
    app = create_app(Settings(static_dir=static_dir))

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="https://anunciosya.example",
    ) as client:
        root = await client.get("/")
        private_route = await client.get("/anunciante/anuncios")
        asset = await client.get("/assets/app.js")
        missing_api = await client.get("/api/v1/no-existe")

    assert root.status_code == 200
    assert "AnunciosYa producción" in root.text
    assert private_route.status_code == 200
    assert "AnunciosYa producción" in private_route.text
    assert asset.status_code == 200
    assert asset.text == "console.log('AnunciosYa');"
    assert missing_api.status_code == 404
    assert missing_api.headers["content-type"].startswith("application/json")
