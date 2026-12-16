import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

load_dotenv()


app = FastAPI(title="Daily Games API")

class OAuthCodeRequest(BaseModel):
    code: str = Field(min_length=1)

@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}

@app.post("/api/token")
def exchange_discord_code(payload: OAuthCodeRequest) -> dict[str, str]:
    client_id = os.getenv("DISCORD_CLIENT_ID")
    client_secret =os.getenv("DISCORD_CLIENT_SECRET")

    if not client_id or not client_secret:
        raise HTTPException(
            status_code=500,
            detail="Discord OAuth credentials are not configured.",
        )

    form_data=urlencode(
        {
            "client_id":client_id,
            "client_secret":client_secret,
            "grant_type":"authorization_code",
            "code":payload.code,
        }
    ).encode("utf-8")

    request=Request(
        "https://discord.com/api/oauth2/token",
        data=form_data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=10) as response:
            token_data = json.load(response)
    except HTTPError as error:
        if error.code in (400,401):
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
        raise HTTPException(status_code=502, detail="Invalid response from Discord OAuth.")

    access_token = token_data.get("access_token")
    if not isinstance(access_token, str):
        raise HTTPException(
            status_code=502,
            detail="Discord OAuth response did not include an access token.",
        )

    return {"access_token": access_token}