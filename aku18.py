"""Aku utility bot: /start, /help, /ping, /myid, /id and /font1-/font4."""

import logging
import os
import sys
import time

from telegram import Update
from telegram.error import InvalidToken
from telegram.ext import Application, CommandHandler, ContextTypes

logging.basicConfig(format="%(asctime)s %(levelname)s %(message)s", level=logging.INFO)
# httpx logs request URLs, and Telegram URLs contain the bot token.
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("aku18")

HELP = (
    "Commands:\n"
    "/ping - check the bot is alive\n"
    "/myid or /id - your Telegram ID\n"
    "/font1 TEXT - bold\n"
    "/font2 TEXT - italic\n"
    "/font3 TEXT - script\n"
    "/font4 TEXT - double-struck"
)

# (uppercase A, lowercase a, digit 0) in Unicode; None leaves digits unchanged.
FONTS = {
    1: (0x1D400, 0x1D41A, 0x1D7CE),
    2: (0x1D434, 0x1D44E, None),
    3: (0x1D4D0, 0x1D4EA, None),
    4: (0x1D538, 0x1D552, 0x1D7D8),
}

# Letters Unicode placed outside the contiguous alphabet blocks.
EXCEPTIONS = {
    2: {"h": "ℎ"},
    4: {"C": "ℂ", "H": "ℍ", "N": "ℕ", "P": "ℙ", "Q": "ℚ", "R": "ℝ", "Z": "ℤ"},
}


def stylize(text: str, font: int) -> str:
    upper, lower, digit = FONTS[font]
    exceptions = EXCEPTIONS.get(font, {})
    out = []
    for ch in text:
        if ch in exceptions:
            out.append(exceptions[ch])
        elif "A" <= ch <= "Z":
            out.append(chr(upper + ord(ch) - ord("A")))
        elif "a" <= ch <= "z":
            out.append(chr(lower + ord(ch) - ord("a")))
        elif digit is not None and "0" <= ch <= "9":
            out.append(chr(digit + ord(ch) - ord("0")))
        else:
            out.append(ch)
    return "".join(out)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(HELP)


async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    began = time.perf_counter()
    sent = await update.effective_message.reply_text("Pong")
    await sent.edit_text(f"Pong: {(time.perf_counter() - began) * 1000:.0f} ms")


async def my_id(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    await update.effective_message.reply_text(f"Your ID: {user.id if user else 'unknown'}")


def font_command(font: int):
    async def handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        parts = update.effective_message.text.split(maxsplit=1)
        if len(parts) < 2:
            reply = f"Usage: /font{font} TEXT"
        else:
            reply = stylize(parts[1], font)
        await update.effective_message.reply_text(reply)

    return handler


def build_app(token: str) -> Application:
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler(["start", "help"], start))
    app.add_handler(CommandHandler("ping", ping))
    app.add_handler(CommandHandler(["myid", "id"], my_id))
    for font in FONTS:
        app.add_handler(CommandHandler(f"font{font}", font_command(font)))
    return app


def main() -> None:
    token = os.environ.get("BOT_TOKEN", "").strip()
    if not token:
        sys.exit("BOT_TOKEN is not set. Add it in the service's Variables tab.")
    log.info("Bot is starting with polling")
    try:
        build_app(token).run_polling(allowed_updates=[Update.MESSAGE])
    except InvalidToken:
        # The library's error message includes the token, so don't let it reach the logs.
        sys.exit("Telegram rejected BOT_TOKEN. Get a new one from @BotFather.")


if __name__ == "__main__":
    main()
