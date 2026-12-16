# Daily Games Bot

A work-in-progress Discord bot for a friend group's daily puzzle scores. The project uses Python, `discord.py`, SQLite, FastAPI, and a small vanilla JavaScript Discord Activity.

## Current status

- The bot parses and stores Connections, Krillion, and RNGdle submissions, and reads Daily Word Wheel result messages.
- The Activity tests the Discord Embedded App SDK connection and the API's same-origin `/health` endpoint, and provides expandable game cards with disabled text-submission previews.
- The API currently provides a health check and Discord OAuth code exchange. Activity score submission and scoreboards are not implemented yet.

## Setup

Requirements: Python 3.15 or newer, [uv](https://docs.astral.sh/uv/), and Node.js with npm.

1. Copy `.env.example` to `.env` and set the Discord bot token, application client ID, and client secret.
2. In `activity`, copy `.env.example` to `.env` and set the public client ID. For tunnel development, also set `DEV_TUNNEL_HOST` to the tunnel hostname, without `https://`.
3. Install Python dependencies and initialize the database:

   ```powershell
   uv sync
   uv run python -m daily_games_bot.storage
   ```

4. Run each backend process in a separate terminal from the project root:

   ```powershell
   uv run python -m daily_games_bot.main
   uv run uvicorn daily_games_bot.api:app --host 127.0.0.1 --port 8000
   ```

5. In another terminal:

   ```powershell
   cd activity
   npm install
   npm run dev
   ```

Discord Activity development also requires the app's Activity settings and URL mapping to be configured in the Discord Developer Portal. A local tunnel can provide an HTTPS URL for testing.

Never commit `.env` files, bot tokens, OAuth client secrets, or the local `scores.db` file. Production hosting and persistent backups are not configured.