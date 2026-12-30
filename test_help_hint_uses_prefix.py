import unittest
from unittest.mock import AsyncMock, Mock, patch

from bot import ButlerBot


class HelpHintUsesPrefixTest(unittest.IsolatedAsyncioTestCase):
    async def test_greeting_reply_names_the_configured_prefix(self):
        bot = ButlerBot(command_prefix="!")
        message = Mock(content="hello butler", mentions=[])
        message.channel.send = AsyncMock()
        with patch.object(bot, "process_commands", AsyncMock()):
            await bot.on_message(message)
        message.channel.send.assert_awaited_once()
        self.assertIn("`!help`", message.channel.send.await_args.args[0])

    async def test_online_greeting_names_the_configured_prefix(self):
        bot = ButlerBot(command_prefix="!", welcome_channel_id=123)
        channel = Mock(send=AsyncMock())
        with (
            patch.object(ButlerBot, "user", Mock(id=1)),
            patch.object(bot, "change_presence", AsyncMock()),
            patch.object(bot, "get_channel", Mock(return_value=channel)),
        ):
            await bot.on_ready()
        channel.send.assert_awaited_once()
        self.assertIn("`!help`", channel.send.await_args.args[0])


if __name__ == "__main__":
    unittest.main()
