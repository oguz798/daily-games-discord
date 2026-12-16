import re
from datetime import datetime


def find_connections_puzzle_number(text: str) -> int | None:
    match = re.search(
        r"^Puzzle[ \t]+#(?P<number>\d+)[ \t]*$",
        text,
        flags=re.IGNORECASE | re.MULTILINE,
    )

    if match is None:
        return None
    return int(match.group("number"))


def count_connections_guesses(text: str) -> int | None:
    rows = re.findall(
        r"^[🟨🟦🟩🟪]{4}[ \t]*$",
        text,
        flags=re.MULTILINE,
    )
    if not rows:
        return None
    return len(rows)


def parse_connections(text: str) -> tuple[str, int, int] | None:
    puzzle_number = find_connections_puzzle_number(text)
    guesses = count_connections_guesses(text)

    if puzzle_number is None or guesses is None:
        return None

    return ("connections", puzzle_number, guesses)


def parse_krillion(text: str) -> tuple[str, int, int] | None:
    match = re.search(
        r"^Krillion[ \t]+#(?P<number>\d+)[^\r\n]*\r?\n(?P<score>\d+)[ \t]*$",
        text,
        flags=re.IGNORECASE | re.MULTILINE,
    )
    if match is None:
        return None

    return (
        "krillion",
        int(match.group("number")),
        int(match.group("score")),
    )


def parse_rngdle(text: str) -> tuple[int, int] | None:
    roll_match = re.search(
        r"^RNGdle[ \t]+(?:🎲[ \t]*)?(?P<roll>\d+)[ \t]*$",
        text,
        flags=re.IGNORECASE | re.MULTILINE,
    )
    ep_match = re.search(
        r"^(?P<ep>\d[\d,]*)[ \t]+EP[ \t]*$",
        text,
        flags=re.IGNORECASE | re.MULTILINE,
    )

    if roll_match is None or ep_match is None:
        return None

    roll = int(roll_match.group("roll"))
    ep = int(ep_match.group("ep").replace(",", ""))

    return roll, ep


def parse_word_wheel(text: str) -> tuple[str, int] | None:
    time_match = re.search(
        r"\bcompleted today's puzzle in (?:(?P<minutes>\d+)m(?:\s+(?P<seconds>\d+)s)?|(?P<only_seconds>\d+)s)\b",
        text,
        flags=re.IGNORECASE,
    )

    date_match = re.search(
        r"^(?P<date>[A-Z]+\s+\d{1,2},\s+\d{4})\s*-\s*[A-Z]+\s*$",
        text,
        flags=re.IGNORECASE | re.MULTILINE,
    )

    if time_match is None or date_match is None:
        return None

    try:
        puzzle_date = (
            datetime.strptime(date_match.group("date"), "%B %d, %Y").date().isoformat()
        )
    except ValueError:
        return None

    if time_match.group("only_seconds") is not None:
        total_seconds = int(time_match.group("only_seconds"))
    else:
        minutes = int(time_match.group("minutes"))
        seconds = int(time_match.group("seconds") or "0")
        total_seconds = minutes * 60 + seconds

    return puzzle_date, total_seconds

def parse_word_wheel_player_name(text: str) -> str | None:
    match = re.search(
        r"^(?P<name>.+?)\s+completed today's puzzle in\b",
        text,
        flags=re.IGNORECASE | re.MULTILINE,
    )
    if match is None:
        return None
    return match.group("name").strip()
