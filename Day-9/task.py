"""Day 9: Telegram LIC information bot with optional, consent-based voice input."""

import asyncio
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
DAY_7 = ROOT / "Day-7"
DAY_8 = ROOT / "Day-8"
for path in (ROOT, DAY_7, DAY_8):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))
load_dotenv(ROOT / ".env")

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update  # noqa: E402
from telegram.ext import (  # noqa: E402
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from handoff import HandoffQueue  # noqa: E402
from lic_agent.assistant import USER_GUIDE  # noqa: E402
from lic_agent.catalog import DISCLAIMER, PolicyCatalog  # noqa: E402
from workforce import get_workforce  # noqa: E402

logger = logging.getLogger(__name__)


def _is_owner(update: Update) -> bool:
    configured_owner = os.getenv("OWNER_CHAT_ID", "").strip()
    chat = update.effective_chat
    return bool(configured_owner and chat and str(chat.id) == configured_owner)


def _handoff_keyboard(ticket_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("Accept", callback_data=f"handoff:accept:{ticket_id}"),
        InlineKeyboardButton("Close", callback_data=f"handoff:close:{ticket_id}"),
    ]])


def transcribe_voice(audio: bytes, filename: str = "voice.ogg") -> str:
    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError("GROQ_API_KEY is required for voice transcription.")
    if len(audio) > 20 * 1024 * 1024:
        raise ValueError("Voice message is too large to transcribe (maximum 20 MB).")

    from groq import Groq

    response = Groq(api_key=os.environ["GROQ_API_KEY"]).audio.transcriptions.create(
        file=(filename, audio),
        model=os.getenv("WHISPER_MODEL", "whisper-large-v3-turbo"),
    )
    transcript = response.text.strip()
    if not transcript:
        raise ValueError("No speech was detected.")
    return transcript


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_message:
        await update.effective_message.reply_text(
            f"{USER_GUIDE}\n\n"
            "Telegram: use /help or /categories. Text questions are sent to Groq "
            "for processing. Voice is optional: read /voice_notice before /voice_consent; "
            "use /voice_stop to disable it.\n\n"
            f"{DISCLAIMER}"
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_message:
        await update.effective_message.reply_text(
            f"{USER_GUIDE}\n\n"
            "Telegram: /categories lists dataset categories. Voice commands: "
            "/voice_notice, /voice_consent, /voice_stop. The configured support contact "
            "can use /pending to review anonymous hand-off tickets.\n\n"
            f"{DISCLAIMER}"
        )


async def voice_notice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data["voice_notice_seen"] = True
    if update.effective_message:
        await update.effective_message.reply_text(
            "Voice audio will be sent to Groq for transcription. Transcribed text may also "
            "be sent to Groq for routing. Do not send personal or confidential details. "
            "If you understand and agree for this bot session, send /voice_consent."
        )


async def voice_consent(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.user_data.get("voice_notice_seen"):
        if update.effective_message:
            await update.effective_message.reply_text(
                "Read /voice_notice first. Voice audio is sent to Groq for transcription."
            )
        return
    context.user_data["voice_consent"] = True
    if update.effective_message:
        await update.effective_message.reply_text(
            "Voice transcription is enabled for this session. Use /voice_notice to review "
            "what is sent, or /voice_stop to turn it off."
        )


async def voice_stop(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data["voice_consent"] = False
    if update.effective_message:
        await update.effective_message.reply_text("Voice transcription disabled.")


async def categories(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_message:
        await update.effective_message.reply_text(
            PolicyCatalog().describe_categories(),
            disable_web_page_preview=True,
        )


async def _handle_question(update: Update, context: ContextTypes.DEFAULT_TYPE,
                           question: str) -> None:
    if not update.effective_message:
        return
    await update.effective_message.reply_text(
        "Checking your question and searching the supplied LIC dataset if it is in scope..."
    )
    result = await asyncio.to_thread(get_workforce().invoke, question)
    await update.effective_message.reply_text(f"Search complete.\n\n{result['reply']}")
    ticket_id = result.get("ticket_id")
    owner_chat = os.getenv("OWNER_CHAT_ID", "").strip()
    if ticket_id and owner_chat:
        await context.bot.send_message(
            chat_id=owner_chat,
            text=f"Anonymous LIC assistance request\nTicket: {ticket_id}\n"
            f"Topic: {result['topic']}",
            reply_markup=_handoff_keyboard(ticket_id),
        )


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    if message and message.text:
        await _handle_question(update, context, message.text.strip())


async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    if not message or not message.voice:
        return
    if not context.user_data.get("voice_consent"):
        await message.reply_text("Read /voice_notice, then send /voice_consent before using voice.")
        return
    if message.voice.file_size and message.voice.file_size > 20 * 1024 * 1024:
        await message.reply_text("Voice message is too large to transcribe (maximum 20 MB).")
        return
    voice_file = await message.voice.get_file()
    audio = bytes(await voice_file.download_as_bytearray())
    from groq import APIError

    try:
        transcript = await asyncio.to_thread(transcribe_voice, audio)
    except (RuntimeError, ValueError) as error:
        await message.reply_text(str(error))
        return
    except APIError:
        logger.exception("Groq voice transcription failed")
        await message.reply_text("Voice transcription failed. Please try a text message.")
        return
    await message.reply_text(f"Transcription: {transcript}")
    await _handle_question(update, context, transcript)


async def pending(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    if not message:
        return
    if not _is_owner(update):
        await message.reply_text("Only the configured LIC support contact can manage tickets.")
        return
    tickets = HandoffQueue().list_tickets("pending")
    if not tickets:
        await message.reply_text("No pending anonymous hand-off tickets.")
        return
    for ticket in tickets:
        await message.reply_text(
            f"{ticket.ticket_id} | {ticket.topic} | {ticket.created_at}\n"
            "The customer question and identity were not stored.",
            reply_markup=_handoff_keyboard(ticket.ticket_id),
        )


async def update_ticket(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if not query:
        return
    if not _is_owner(update):
        await query.answer("Only the configured LIC support contact can manage tickets.", show_alert=True)
        return
    parts = (query.data or "").split(":")
    if len(parts) != 3 or parts[0] != "handoff" or parts[1] not in {"accept", "close"}:
        await query.answer("Invalid ticket action.", show_alert=True)
        return
    try:
        ticket = HandoffQueue().update_status(
            parts[2],
            status="accepted" if parts[1] == "accept" else "closed",
        )
    except ValueError as error:
        await query.answer(str(error), show_alert=True)
        return
    await query.answer("Ticket updated.")
    if query.message:
        await query.edit_message_text(
            f"{ticket.ticket_id} | {ticket.topic} | {ticket.status}\n"
            "No customer details were stored."
        )


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("TELEGRAM_BOT_TOKEN is missing. Add your BotFather token to the root .env.")
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("categories", categories))
    app.add_handler(CommandHandler("voice_notice", voice_notice))
    app.add_handler(CommandHandler("voice_consent", voice_consent))
    app.add_handler(CommandHandler("voice_stop", voice_stop))
    app.add_handler(CommandHandler("pending", pending))
    app.add_handler(CallbackQueryHandler(update_ticket, pattern=r"^handoff:"))
    app.add_handler(MessageHandler(filters.VOICE, handle_voice))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.run_polling()


if __name__ == "__main__":
    main()
