from sqlalchemy import text

from engine.prices import get_engine


def create_tables(engine):
    contributor_sql = """
    CREATE TABLE IF NOT EXISTS contributors(
        id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        name TEXT NOT NULL UNIQUE,
        kind TEXT NOT NULL CHECK (kind IN ('factor', 'random', 'cheater')),
        created_at TIMESTAMPTZ NOT NULL DEFAULT now()
    )
    """

    ideas_sql = """
    CREATE TABLE IF NOT EXISTS ideas(
        id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        contributor_id INTEGER NOT NULL REFERENCES contributors(id),
        ticker TEXT NOT NULL,
        direction SMALLINT NOT NULL CHECK (direction IN (1, -1)),
        horizon_days SMALLINT NOT NULL CHECK (horizon_days IN (1, 5, 20)),
        submitted_at TIMESTAMPTZ NOT NULL
    )
    """

    with engine.begin() as conn:
        conn.execute(text(contributor_sql))
        conn.execute(text(ideas_sql))


if __name__ == "__main__":
    engine = get_engine()
    create_tables(engine)