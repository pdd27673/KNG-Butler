import random
import unittest

from bot import choose_one, create_bot, make_loadout, parse_optional_int, roll_dice


class ButlerHelpersTest(unittest.TestCase):
    def test_roll_dice_is_seedable(self):
        rolls, total = roll_dice("2d6", random.Random(7))
        self.assertEqual(rolls, [3, 2])
        self.assertEqual(total, 5)

    def test_roll_dice_rejects_unbounded_requests(self):
        with self.assertRaisesRegex(ValueError, "between 1 and 20"):
            roll_dice("21d6")

    def test_loadout_has_every_slot(self):
        result = make_loadout(random.Random(1))
        self.assertEqual(set(result), {"Primary", "Secondary", "Perks", "Lethal", "Tactical"})
        self.assertTrue(all(result.values()))

    def test_choose_one_ignores_blank_options(self):
        self.assertEqual(choose_one(("", " tacos "), random.Random(1)), "tacos")
        with self.assertRaises(ValueError):
            choose_one(("", "  "))

    def test_optional_int(self):
        self.assertEqual(parse_optional_int(None), None)
        self.assertEqual(parse_optional_int("123"), 123)
        with self.assertRaises(ValueError):
            parse_optional_int("not-a-number")

    def test_bot_factory_registers_the_useful_commands(self):
        bot = create_bot()
        self.assertTrue({"ping", "drop", "loadout", "roll", "choose", "quote", "serverinfo"}.issubset(bot.all_commands))


if __name__ == "__main__":
    unittest.main()
