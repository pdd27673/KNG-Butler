import asyncio
import random
import unittest
from unittest.mock import AsyncMock

from bot import roll, roll_dice


class RollWithoutCountTest(unittest.TestCase):
    def test_d20_rolls_one_die(self):
        try:
            result = roll_dice("d20", random.Random(7))
        except ValueError as exc:
            result = str(exc)
        self.assertEqual(result, roll_dice("1d20", random.Random(7)))

    def test_roll_command_without_argument_rolls_a_d20(self):
        ctx = AsyncMock()
        asyncio.run(roll.callback(ctx))
        ctx.send.assert_awaited_once()
        self.assertRegex(ctx.send.await_args.args[0], r"^🎲 d20: \*\*(\d+)\*\* \(\1\)$")


if __name__ == "__main__":
    unittest.main()
