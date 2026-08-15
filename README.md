# KNG Butler

The Kewl n the Gang Discord companion, revived for the crew.

## What changed

- Updated the runtime to `discord.py 2.7.1`.
- Removed the obsolete COVID/search dependencies and the dead network code.
- Moved the token, prefix, and welcome channel to environment variables.
- Replaced duplicated keyword handling with normal commands plus a direct Butler mention response.
- Added `drop`, `loadout`, `roll`, `choose`, `quote`, and `serverinfo` commands while keeping the old personality commands.
- Added a small standard-library test suite for the command helpers and bot factory.

## Run it

1. Create a Python 3.8+ virtual environment.
2. Install dependencies with `python -m pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` or export its values in the service environment. The launcher reads environment variables directly; it does not load `.env` files.
4. Enable **Message Content Intent** and **Server Members Intent** for the bot in the Discord Developer Portal.
5. Run `python bot.py`.

The token must be provided as `DISCORD_TOKEN`. Never commit it. The original repository history contains an old token, so revoke/rotate it before deploying this revival.

## Commands

All commands use the configured prefix, `.` by default:

`help`, `ping`, `hello`, `drop`, `loadout`, `roll`, `choose`, `quote`, `serverinfo`, `die`, `credits`, and `creditz`.

Examples: `.roll 2d6`, `.choose pizza tacos`, `.quote fmj`.

## Next useful upgrades

The next phase should add a small SQLite-backed game-night layer: scheduled sessions, RSVP tracking, and a rotating “who is online?” nudge. Those features need a product decision about which channel and timezone the KNG crew wants, so they are intentionally not guessed into this first revival.
