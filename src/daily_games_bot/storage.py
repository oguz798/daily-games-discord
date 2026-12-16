import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "scores.db"


def initialize_database() -> None:
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.execute(
            """
                CREATE TABLE IF NOT EXISTS scores (
                    game TEXT NOT NULL,
                    puzzle_key TEXT NOT NULL,
                    player_key TEXT NOT NULL,
                    player_name TEXT NOT NULL,
                    score_value INTEGER NOT NULL,
                    score_unit TEXT NOT NULL,
                    submitted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (game, puzzle_key, player_key)
                )
                """
        )
        score_columns = {
            row[1] for row in connection.execute("PRAGMA table_info(scores)")
        }
        if "puzzle_date" not in score_columns:
            connection.execute("ALTER TABLE scores ADD COLUMN puzzle_date TEXT")
        connection.execute(
            """
                CREATE TABLE IF NOT EXISTS scoreboard_messages (
                    game TEXT NOT NULL,
                    puzzle_key TEXT NOT NULL,
                    channel_id INTEGER NOT NULL,
                    message_id INTEGER NOT NULL,
                    PRIMARY KEY (game, puzzle_key)
                )
                """
        )


def save_score(
    connection: sqlite3.Connection,
    game: str,
    puzzle_key: str,
    player_key: str,
    player_name: str,
    score_value: int,
    score_unit: str,
    puzzle_date: str | None = None,
) -> None:
    connection.execute(
        """
        INSERT INTO scores(
            game,
            puzzle_key,
            puzzle_date,
            player_key,
            player_name,
            score_value,
            score_unit
        )
        VALUES (?,?,?,?,?,?,?)
        ON CONFLICT (game,puzzle_key, player_key) DO UPDATE SET
            puzzle_date = COALESCE(excluded.puzzle_date, scores.puzzle_date),
            player_name = excluded.player_name,
            score_value = excluded.score_value,
            score_unit = excluded.score_unit,
            submitted_at = CURRENT_TIMESTAMP
        """,
        (
            game,
            puzzle_key,
            puzzle_date,
            player_key,
            player_name,
            score_value,
            score_unit,
        ),
    )


if __name__ == "__main__":
    initialize_database()
    print(f"Initialized database at {DB_PATH}")
