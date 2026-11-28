from asyncio import sleep
from html import escape
from re import search as re_search
from urllib.parse import urlparse

from niquests import AsyncSession
from pyrogram.enums import ButtonStyle

from .. import LOGGER
from ..core.config_manager import Config
from ..helper.ext_utils.bot_utils import new_task
from ..helper.ext_utils.bypass_formatter import format_bypass_result
from ..helper.telegram_helper.button_build import ButtonMaker
from ..helper.telegram_helper.message_utils import send_message


def extract_url_from_text(text: str) -> str | None:
    if not text:
        return None
    match = re_search(r"https?://\S+", text)
    return match.group(0) if match else None


def api_error_detail(response) -> str | None:
    try:
        detail = response.json().get("detail")
    except Exception:
        return None
    return detail if isinstance(detail, str) and detail.strip() else None


async def remove_message(message):
    if not message or isinstance(message, str):
        return
    try:
        await message.delete()
    except Exception as error:
        LOGGER.warning("Could not delete waiting message: %s", error)


@new_task
async def bypass(_, message):
    url = None

    if len(message.command) >= 2:
        url = message.command[1].strip()
    elif message.reply_to_message:
        replied = message.reply_to_message
        url = extract_url_from_text(replied.text or replied.caption)

    if not url:
        return await send_message(
            message,
            "<b>Usage:</b> <code>/bypass https://example.com/file</code>\n\n"
            "Send a supported URL after <code>/bypass</code> or <code>/b</code>, "
            "or reply to a message containing a link.",
        )

    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return await send_message(
            message,
            "<b>Invalid URL.</b> Send a complete http(s) link.",
        )

    api_url = (Config.BYPASS_API or "").strip().rstrip("/")
    if not api_url:
        LOGGER.error("BYPASS_API is not configured")
        return await send_message(
            message,
            "<b>Bypass service is not configured.</b> "
            "Please contact the bot owner.",
        )

    waiting = await send_message(
        message,
        f"<i>Resolving direct link for:</i>\n<code>{escape(url)}</code>",
    )

    try:
        async with AsyncSession(timeout=45) as client:
            response = await client.get(f"{api_url}/v4", params={"url": url})

        status = response.status_code
        if status in (400, 409, 422):
            detail = api_error_detail(response) or "Invalid or unsupported URL."
            text = f"<b>Error:</b> <code>{escape(detail)}</code>"
        elif status == 429:
            text = "<b>Error:</b> <code>Too many requests. Try again later.</code>"
        elif status >= 400:
            text = f"<b>Error:</b> <code>Bypass API error {status}</code>"
        else:
            data = response.json()
            if isinstance(data, dict):
                text = format_bypass_result(data, url)
            else:
                text = "<b>Error:</b> <code>Unexpected API response.</code>"

    except ValueError as error:
        LOGGER.error("Bypass API request failed: %s", error)
        text = "<b>Error:</b> <code>Could not resolve the direct link right now.</code>"
    except Exception:
        LOGGER.exception("Unexpected /bypass command failure")
        text = "<b>Error:</b> <code>Could not resolve the direct link right now.</code>"

    pages = text if isinstance(text, list) else [text]

    buttons = ButtonMaker()
    buttons.url_button("Developer", "https://t.me/TheZake", style=ButtonStyle.PRIMARY)
    buttons.url_button(
        "⭐ Source Code",
        "https://github.com/ImKrishana/Poster-Scraper-Bot",
        style=ButtonStyle.SUCCESS,
    )
    markup = buttons.build_menu(2)

    await remove_message(waiting)

    sent = None
    for index, page in enumerate(pages):
        reply_markup = markup if index == len(pages) - 1 else None
        sent = await send_message(message, page, reply_markup)
        if index < len(pages) - 1:
            await sleep(0.5)

    return sent
