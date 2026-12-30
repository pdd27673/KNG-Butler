"""KNG Butler: a small Discord companion for the Kewl n the Gang server."""

from __future__ import annotations

import logging
import os
import random
import re
from typing import Iterable, Mapping

import discord
from discord.ext import commands


LOGGER = logging.getLogger("kng-butler")
DEFAULT_PREFIX = "."
STATUS_MESSAGES = ("with the KNG crew", "on KNG duty", "waiting for orders")

HELLO_RESPONSES = (
    "***grumble*** Yes, Sir?",
    "Top of the morning to you, Sir!",
    "Hello, Sir. How are you?",
    "Bot Butler here, sir!",
    "**Wasssuup!**",
)
LAST_WORDS = (
    "why have you brought my short life to an end",
    "i could have done so much more",
    "i have a family, kill them instead",
    "Red suit Yegor... will get you.",
)
DROPS = (
    "Superstore",
    "Promenade",
    "Dam",
    "Train",
    "Stadium",
    "Port",
    "Prison",
    "Farmland",
    "Quarry",
    "Pool",
    "Storage Town",
    "Airport",
    "Park",
    "TV Station",
    "Military Base",
)
QUOTES = {
    "airplane": (
        "Joey, have you ever been in a Turkish prison?",
        "Looks like the foot is on the other hand now, Mr. Kramer!",
        "Is there anyone on board who knows how to fly a plane?",
    ),
    "fmj": (
        "From now on you will speak only when spoken to, and the first and last words out of your filthy sewers will be 'Sir.'",
        "It looks to me like the best part of you ran down the crack of your mama's ass and ended up as a brown stain on the mattress.",
        "How tall are you? I didn't know they stacked shit that high.",
    ),
}
LOADOUT_TABLE = {
    "Primary": (
        "M4A1",
        "Kar98k",
        "HDR",
        "PKM",
        "Grau 5.56",
        "RAM-7",
        "M13",
        "AK-47",
    ),
    "Secondary": (
        "Origin 12",
        "Renetti",
        "Kali Sticks",
        "P90",
        "MP5",
        "MP7",
        "RPG",
    ),
    "Perks": (
        "Double Time + Amped",
        "E.O.D. + Tracker",
        "Scavenger + Battle Hardened",
        "Cold-Blooded + Shrapnel",
    ),
    "Lethal": ("C4", "Claymore", "Semtex", "Frag", "Throwing Knife"),
    "Tactical": ("Flash", "Smoke", "Stun", "Gas", "Stim"),
}
DICE_PATTERN = re.compile(r"^(?:(?P<count>\d*)[dD])?(?P<sides>\d+)$")


def parse_optional_int(value: str | None) -> int | None:
    """Parse an optional positive integer environment setting."""

    if not value:
        return None
    try:
        parsed = int(value)
    except ValueError as exc:
        raise ValueError(f"Expected a number, got {value!r}") from exc
    if parsed <= 0:
        raise ValueError("The value must be greater than zero")
    return parsed


def roll_dice(spec: str, rng: random.Random | random = random) -> tuple[list[int], int]:
    """Roll a bounded dice expression such as ``2d6`` or ``20``."""

    match = DICE_PATTERN.fullmatch(spec.strip())
    if not match:
        raise ValueError("Use NdS notation, for example `2d6` or `d20`.")

    count = int(match.group("count") or 1)
    sides = int(match.group("sides"))
    if not 1 <= count <= 20:
        raise ValueError("You may roll between 1 and 20 dice at a time.")
    if not 2 <= sides <= 1000:
        raise ValueError("Dice must have between 2 and 1,000 sides.")

    rolls = [rng.randint(1, sides) for _ in range(count)]
    return rolls, sum(rolls)


def make_loadout(rng: random.Random | random = random) -> Mapping[str, str]:
    """Create one playful, deterministic-when-seeded KNG loadout."""

    return {name: rng.choice(options) for name, options in LOADOUT_TABLE.items()}


def choose_one(options: Iterable[str], rng: random.Random | random = random) -> str:
    """Choose one non-empty option, raising a user-friendly error otherwise."""

    values = [option.strip() for option in options if option.strip()]
    if not values:
        raise ValueError("Give me at least one option to choose from.")
    return rng.choice(values)


def build_intents() -> discord.Intents:
    intents = discord.Intents.default()
    intents.message_content = True
    intents.members = True
    return intents


class ButlerBot(commands.Bot):
    """Bot implementation kept in a factory-friendly class for testing."""

    def __init__(self, *, command_prefix: str = DEFAULT_PREFIX, welcome_channel_id: int | None = None):
        super().__init__(
            command_prefix=command_prefix,
            intents=build_intents(),
            help_command=commands.DefaultHelpCommand(no_category="Other"),
        )
        self.welcome_channel_id = welcome_channel_id
        self._announced_ready = False

    async def on_ready(self) -> None:
        if self.user is None:
            return
        LOGGER.info("Logged in as %s (%s)", self.user, self.user.id)
        await self.change_presence(activity=discord.Game(name=random.choice(STATUS_MESSAGES)))

        if self._announced_ready or self.welcome_channel_id is None:
            return
        channel = self.get_channel(self.welcome_channel_id)
        if channel is not None:
            await channel.send(f"👋🏼 Butler is back on duty. Type `{self.command_prefix}help` for orders.")
            self._announced_ready = True
        else:
            LOGGER.warning("Welcome channel %s was not found", self.welcome_channel_id)

    async def on_member_join(self, member: discord.Member) -> None:
        try:
            await member.send(
                f"Howdy {member.display_name}, welcome to the KNG Lounge! "
                "Help yourself; dabs are still on the table."
            )
        except discord.Forbidden:
            LOGGER.info("Could not DM new member %s", member)

    async def on_message(self, message: discord.Message) -> None:
        if self.user is not None and message.author.id == self.user.id:
            return

        await self.process_commands(message)

        content = message.content.strip().lower()
        mentioned = self.user is not None and self.user in message.mentions
        if content in {"hello butler", "hey butler"} or mentioned:
            await message.channel.send(f"At your service, sir. Type `{self.command_prefix}help` to see what I can do.")

    async def on_command_error(self, ctx: commands.Context, error: commands.CommandError) -> None:
        if isinstance(error, commands.CommandNotFound):
            return
        if isinstance(error, commands.MissingRequiredArgument):
            await ctx.send(f"Missing `{error.param.name}`. Type `{ctx.clean_prefix}help {ctx.command}` for help.")
            return
        if isinstance(error, commands.BadArgument):
            await ctx.send("I couldn't understand that order. Check the command's help and try again.")
            return
        LOGGER.error("Command %s failed", getattr(ctx.command, "qualified_name", "unknown"), exc_info=error)
        await ctx.send("That order went sideways. Try again in a moment, sir.")


bot = ButlerBot(
    command_prefix=os.getenv("BUTLER_PREFIX", DEFAULT_PREFIX),
    welcome_channel_id=parse_optional_int(os.getenv("WELCOME_CHANNEL_ID")),
)


@bot.command(name="ping", help="Check whether Butler is awake.")
async def ping(ctx: commands.Context[ButlerBot]) -> None:
    await ctx.send(f"**Pong!** Your latency is {round(ctx.bot.latency * 1000)}ms, sir.")


@bot.command(name="hello", help="Get a proper Butler greeting.")
async def hello(ctx: commands.Context[ButlerBot]) -> None:
    await ctx.send(random.choice(HELLO_RESPONSES))


@bot.command(name="die", help="Ask Butler for dramatic last words.")
async def die(ctx: commands.Context[ButlerBot]) -> None:
    await ctx.send(random.choice(LAST_WORDS))


@bot.command(name="drop", help="Pick a nostalgic Warzone drop location.")
async def drop(ctx: commands.Context[ButlerBot]) -> None:
    await ctx.send(f"May I suggest **{random.choice(DROPS)}**, sir?")


@bot.command(name="loadout", help="Generate a chaotic KNG loadout.")
async def loadout(ctx: commands.Context[ButlerBot]) -> None:
    result = make_loadout()
    embed = discord.Embed(
        title="KNG Loadout",
        description="Fully randomized. Fill in the attachments, then blame the Butler.",
        color=discord.Color.blurple(),
    )
    for name, value in result.items():
        embed.add_field(name=name, value=value, inline=name in {"Lethal", "Tactical"})
    await ctx.send(embed=embed)


@bot.command(name="roll", help="Roll dice, such as `.roll 2d6` or `.roll d20`.")
async def roll(ctx: commands.Context[ButlerBot], dice: str = "d20") -> None:
    try:
        rolls, total = roll_dice(dice)
    except ValueError as exc:
        await ctx.send(str(exc))
        return
    detail = ", ".join(str(value) for value in rolls)
    await ctx.send(f"🎲 {dice}: **{total}** ({detail})")


@bot.command(name="choose", help="Choose between two or more options.")
async def choose(ctx: commands.Context[ButlerBot], *options: str) -> None:
    if len(options) < 2:
        await ctx.send(f"Give me at least two options, sir. Example: `{ctx.clean_prefix}choose pizza tacos`.")
        return
    await ctx.send(f"I choose **{choose_one(options)}**.")


@bot.command(name="quote", help="Get an Airplane! or Full Metal Jacket quote.")
async def quote(ctx: commands.Context[ButlerBot], category: str = "airplane") -> None:
    category = category.lower()
    if category == "all":
        choices = tuple(quote_text for values in QUOTES.values() for quote_text in values)
    elif category in QUOTES:
        choices = QUOTES[category]
    else:
        await ctx.send("Choose `airplane`, `fmj`, or `all`, sir.")
        return
    await ctx.send(random.choice(choices))


@bot.command(name="serverinfo", help="Show a few facts about this Discord server.")
async def serverinfo(ctx: commands.Context[ButlerBot]) -> None:
    if ctx.guild is None:
        await ctx.send("That order only works inside a server, sir.")
        return
    embed = discord.Embed(title=ctx.guild.name, color=discord.Color.dark_gold())
    embed.add_field(name="Members", value=str(ctx.guild.member_count or "unknown"))
    embed.add_field(name="Channels", value=str(len(ctx.guild.channels)))
    embed.add_field(name="Created", value=discord.utils.format_dt(ctx.guild.created_at, "D"), inline=False)
    await ctx.send(embed=embed)


@bot.command(name="credits", help="Show who built the Butler.")
async def credits(ctx: commands.Context[ButlerBot]) -> None:
    await ctx.send("Made by `Magnum` — revived for the KNG crew.")


@bot.command(name="creditz", help="Ask for the Butler's version of the credits.")
async def creditz(ctx: commands.Context[ButlerBot]) -> None:
    await ctx.send("**No one but me!**")


def create_bot() -> ButlerBot:
    """Return a fresh configured bot for tests or an external launcher."""

    instance = ButlerBot(
        command_prefix=os.getenv("BUTLER_PREFIX", DEFAULT_PREFIX),
        welcome_channel_id=parse_optional_int(os.getenv("WELCOME_CHANNEL_ID")),
    )
    for command in bot.commands:
        if command.name != "help":
            instance.add_command(command.copy())
    return instance


def main() -> None:
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise SystemExit("DISCORD_TOKEN is required; set it in the environment before starting Butler.")
    logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
    create_bot().run(token)


if __name__ == "__main__":
    main()
