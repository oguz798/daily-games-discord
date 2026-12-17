import json
import os
import sqlite3
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, closing
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from daily_games_bot.parser import parse_connections
from daily_games_bot.storage import DB_PATH, initialize_database, save_score

load_dotenv()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    initialize_database()
    yield


app = FastAPI(title="Daily Games API", lifespan=lifespan)
bearer_scheme = HTTPBearer(auto_error=False)

DISCORD_USER_AGENT = "daily-games-bot (https://github.com/oguz798/daily-games-discord, 0.1.0)"

class OAuthCodeRequest(BaseModel):
    code: str = Field(min_length=1)


class ConnectionsSubmission(BaseModel):
    share_text: str = Field(min_length=1, max_length=2000)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/preview/connections")
def preview_connections(
    payload: ConnectionsSubmission,
) -> dict[str, int | str]:
    result = parse_connections(payload.share_text)
    if result is None:
        raise HTTPException(
            status_code=422, detail="Could not parse a Connections share."
        )

    game, puzzle_number, guesses = result
    return {
        "game": game,
        "puzzle_number": puzzle_number,
        "score": guesses,
        "score_unit": "guesses",
    }


def get_discord_user(access_token: str) -> dict[str, str]:
    request = Request(
        "https://discord.com/api/v10/users/@me",
        headers={
            "Authorization": f"Bearer {access_token}",
            "User-Agent": DISCORD_USER_AGENT,
        },
    )

    try:
        with urlopen(request, timeout=10) as response:
            user_data = json.load(response)
    except HTTPError as error:
        if error.code in (401, 403):
            raise HTTPException(
                status_code=error.code,
                detail="Discord rejected the access token.",
            ) from error
        raise HTTPException(
            status_code=502,
            detail=f"Discord user lookup failed (HTTP {error.code}).",
        ) from error
    except URLError as error:
        raise HTTPException(
            status_code=502,
            detail="Could not reach Discord user API.",
        ) from error

    if not isinstance(user_data, dict):
        raise HTTPException(status_code=502, detail="Invalid Discord user response.")

    user_id = user_data.get("id")
    display_name = user_data.get("global_name") or user_data.get("username")
    if not isinstance(user_id, str) or not isinstance(display_name, str):
        raise HTTPException(
            status_code=502, detail="Discord user response is incomplete."
        )

    return {"id": user_id, "name": display_name}


@app.post("/api/scores/connections")
def submit_connections(
    payload: ConnectionsSubmission,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict[str, int | str]:
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="A Discord bearer token is required.",
        )

    user = get_discord_user(credentials.credentials)
    result = parse_connections(payload.share_text)

    if result is None:
        raise HTTPException(
            status_code=422,
            detail="Could not parse a Connections share.",
        )

    game, puzzle_number, guesses = result

    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        save_score(
            connection,
            game=game,
            puzzle_key=str(puzzle_number),
            player_key=user["id"],
            player_name=user["name"],
            score_value=guesses,
            score_unit="guesses",
        )

    return {
        "game": game,
        "puzzle_number": puzzle_number,
        "score": guesses,
        "score_unit": "guesses",
    }


@app.post("/api/token")
def exchange_discord_code(payload: OAuthCodeRequest) -> dict[str, str]:
    client_id = os.getenv("DISCORD_CLIENT_ID")
    client_secret = os.getenv("DISCORD_CLIENT_SECRET")

    if not client_id or not client_secret:
        raise HTTPException(
            status_code=500,
            detail="Discord OAuth credentials are not configured.",
        )

    form_data = urlencode(
        {
            "client_id": client_id,
            "client_secret": client_secret,
            "grant_type": "authorization_code",
            "code": payload.code,
        }
    ).encode("utf-8")

    request = Request(
        "https://discord.com/api/oauth2/token",
        data=form_data,
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": DISCORD_USER_AGENT,
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=10) as response:
            token_data = json.load(response)
    except HTTPError as error:
        if error.code in (400, 401):
            raise HTTPException(
                status_code=401,
                detail="Discord rejected the authorization code.",
            ) from error
        raise HTTPException(
            status_code=502,
            detail="Discord OAuth returned an error.",
        ) from error
    except URLError as error:
        raise HTTPException(
            status_code=502,
            detail="Could not reach Discord OAuth.",
        ) from error

    if not isinstance(token_data, dict):
        raise HTTPException(
            status_code=502, detail="Invalid response from Discord OAuth."
        )

    access_token = token_data.get("access_token")
    if not isinstance(access_token, str):
        raise HTTPException(
            status_code=502,
            detail="Discord OAuth response did not include an access token.",
        )

    return {"access_token": access_token}
