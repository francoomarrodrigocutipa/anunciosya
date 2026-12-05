from sqlalchemy.engine import make_url


def async_database_url(value: str) -> str:
    url = make_url(value)
    query = dict(url.query)
    ssl_mode = query.pop("sslmode", None)
    query.pop("channel_binding", None)
    if ssl_mode is not None and "ssl" not in query:
        query["ssl"] = ssl_mode
    if url.drivername in {
        "postgres",
        "postgresql",
        "postgresql+psycopg",
        "postgresql+psycopg2",
    }:
        url = url.set(drivername="postgresql+asyncpg")
    return url.set(query=query).render_as_string(hide_password=False)


def migration_database_url(value: str) -> str:
    url = make_url(value)
    query = dict(url.query)
    ssl_mode = query.pop("ssl", None)
    if ssl_mode is not None and "sslmode" not in query:
        query["sslmode"] = ssl_mode
    query.pop("channel_binding", None)
    url = url.set(drivername="postgresql+psycopg", query=query)
    return url.render_as_string(hide_password=False)
