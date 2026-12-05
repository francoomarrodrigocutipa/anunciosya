from app.core.config import Settings
from app.database.urls import migration_database_url


def test_supabase_session_pooler_url_is_normalized_for_async_runtime() -> None:
    settings = Settings(
        database_url=(
            "postgresql://postgres.projectref:secret@aws-0-us-west-1.pooler.supabase.com:5432"
            "/postgres?sslmode=require&channel_binding=require"
        )
    )

    assert settings.database_url == (
        "postgresql+asyncpg://postgres.projectref:secret@"
        "aws-0-us-west-1.pooler.supabase.com:5432/postgres?ssl=require"
    )


def test_supabase_async_url_is_converted_for_psycopg_migrations() -> None:
    assert migration_database_url(
        "postgresql+asyncpg://postgres.projectref:secret@"
        "aws-0-us-west-1.pooler.supabase.com:5432/postgres?ssl=require"
    ) == (
        "postgresql+psycopg://postgres.projectref:secret@"
        "aws-0-us-west-1.pooler.supabase.com:5432/postgres"
        "?sslmode=require"
    )
