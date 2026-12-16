import os
import sqlite3
from contextlib import closing
from datetime import datetime
from zoneinfo import ZoneInfo

import discord
from discord.ext import commands
from dotenv import load_dotenv

from daily_games_bot.parser import (
    parse_connections,
    parse_krillion,
    parse_rngdle,
    parse_word_wheel,
    parse_word_wheel_player_name,
)
from daily_games_bot.storage import DB_PATH, initialize_database, save_score

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
WHEEL_APP_ID = 1414977398377545749

if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN is missing. Add it to the .env file.")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")


@bot.command()
async def ping(ctx: commands.Context):
    await ctx.send("Pong!")


@bot.command(name="replaywheel")
async def replay_wheel(ctx: commands.Context):
    try:
        async for message in ctx.channel.history(limit=50):
            if message.author.id == WHEEL_APP_ID:
                await watch_wheel_messages(message)
                await ctx.send(
                    "Replayed the latest Wheel app message; check the terminal."
                )
                return
    except discord.Forbidden:
        await ctx.send(
            "I need Read Message History in this channel to replay an app message."
        )
        return

    await ctx.send("No recent Wheel app message found in this channel.")


def log_wordle_message(message: discord.Message) -> None:
    print(f"\nWordle message id={message.id} author_id={message.author.id}")
    print(f"created_at={message.created_at.isoformat()}")
    print(f"edited_at={message.edited_at!r}")
    print(f"content={message.content!r}")
    print(f"embed_count={len(message.embeds)}")

    for index, embed in enumerate(message.embeds, start=1):
        print(f"embed[{index}].title={embed.title!r}")
        print(f"embed[{index}].description={embed.description!r}")
        print(
            f"embed[{index}].fields={[(field.name, field.value) for field in embed.fields]!r}"
        )
        print(f"embed[{index}].has_image={bool(getattr(embed.image, 'url', None))}")

    print(
        "attachments=",
        [(item.filename, item.content_type, item.size) for item in message.attachments],
    )


@bot.command(name="inspectwordle")
async def inspect_wordle_history(ctx: commands.Context):
    if getattr(ctx.channel, "name", None) != "general":
        print("Run !inspectwordle in general")
        return

    logged = 0
    try:
        async for message in ctx.channel.history(limit=100):
            if not message.author.bot or message.author.name.casefold() != "wordle":
                continue

            log_wordle_message(message)
            logged += 1
    except discord.Forbidden:
        print("Missing Read History permission in #general.")

    print(f"Logged {logged} recent Wordle messages.")


@bot.listen("on_message")
async def watch_wheel_messages(message: discord.Message):
    if message.author.id != WHEEL_APP_ID:
        return

    parts = [message.content]
    for embed in message.embeds:
        if embed.title:
            parts.append(embed.title)
        if embed.description:
            parts.append(embed.description)
        for field in embed.fields:
            name = field.name
            value = field.value

            if name is not None:
                parts.append(name)
            if value is not None:
                parts.append(value)

    text = "\n".join(part for part in parts if part)
    result = parse_word_wheel(text)
    player_name = parse_word_wheel_player_name(text)

    if result is None or player_name is None:
        print(f"Wheel message not saved:result={result}, player_name={player_name}")
        return
    puzzle_date, seconds = result
    player_key = f"wheel:{player_name.casefold()}"

    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        save_score(
            connection,
            game="daily_word_wheel",
            puzzle_key=puzzle_date,
            player_key=player_key,
            player_name=player_name,
            score_value=seconds,
            score_unit="seconds",
            puzzle_date=puzzle_date,
        )
    print(f"Saved Wheel score for {player_name}: {puzzle_date}, {seconds} seconds")


@bot.command(name="testconnections")
async def test_connections(ctx: commands.Context):
    share_text = ctx.message.content.partition("\n")[2]
    result = parse_connections(share_text)

    if result is None:
        await ctx.send("I couldnt parse that connections result.")
        return

    game, puzzle_number, guesses = result

    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        save_score(
            connection,
            game=game,
            puzzle_key=str(puzzle_number),
            player_key=str(ctx.author.id),
            player_name=ctx.author.display_name,
            score_value=guesses,
            score_unit="guesses",
        )
    await ctx.send(f"Saved {game} puzzle #{puzzle_number}: {guesses} guesses.")


@bot.command(name="testkrillion")
async def test_krillion(ctx: commands.Context):
    share_text = ctx.message.content.partition("\n")[2]
    result = parse_krillion(share_text)

    if result is None:
        await ctx.send("I couldnt parse that Krillion result.")
        return

    game, puzzle_number, score = result

    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        save_score(
            connection,
            game=game,
            puzzle_key=str(puzzle_number),
            player_key=str(ctx.author.id),
            player_name=ctx.author.display_name,
            score_value=score,
            score_unit="points",
        )

    await ctx.send(f"Saved {game} puzzle #{puzzle_number}: {score} points.")


@bot.command(name="testrngdle")
async def test_rngdle(ctx: commands.Context):
    share_text = ctx.message.content.partition("\n")[2]
    result = parse_rngdle(share_text)

    if result is None:
        await ctx.send("I couldn't parse that RNGdle result.")
        return

    roll, ep = result
    puzzle_date = (
        ctx.message.created_at.astimezone(ZoneInfo("Europe/London")).date().isoformat()
    )

    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        save_score(
            connection,
            game="rngdle",
            puzzle_key=puzzle_date,
            player_key=str(ctx.author.id),
            player_name=ctx.author.display_name,
            score_value=ep,
            score_unit="EP",
            puzzle_date=puzzle_date,
        )

    await ctx.send(f"Saved RNGdle roll {roll} for {puzzle_date}: {ep:,} EP.")


@bot.command(name="testwheel")
async def test_wheel(ctx: commands.Context):
    share_text = ctx.message.content.partition("\n")[2]
    result = parse_word_wheel(share_text)

    if result is None:
        await ctx.send("I couldnt parse that Daily Word Wheel result.")
        return

    puzzle_date, seconds = result
    await ctx.send(f"Parsed Daily Word Wheel {puzzle_date}: {seconds} seconds.")


def main():
    assert TOKEN is not None
    initialize_database()
    bot.run(TOKEN)


if __name__ == "__main__":
    main()
