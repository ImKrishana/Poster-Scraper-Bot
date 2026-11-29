# ruff: noqa: F403, F405

from pyrogram.filters import command, regex
from pyrogram.handlers import CallbackQueryHandler, MessageHandler
from pyrogram.types import BotCommand

from ..core.config_manager import Config
from ..helper.ext_utils.help_messages import BOT_COMMANDS
from ..helper.telegram_helper.bot_commands import BotCommands
from ..helper.telegram_helper.filters import CustomFilters
from ..helper.telegram_helper.tg_utils import verified
from ..modules import *
from .tg_client import TgClient


async def add_handlers():
    TgClient.bot.add_handler(
        MessageHandler(
            verified(search),
            filters=command(BotCommands.SearchCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        CallbackQueryHandler(search_cb, filters=regex("^sr "))
    )
    TgClient.bot.add_handler(
        MessageHandler(
            verified(overlap),
            filters=command(BotCommands.OverlapCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        CallbackQueryHandler(overlap_cb, filters=regex("^ov "))
    )
    TgClient.bot.add_handler(
        MessageHandler(
            send_bot_settings,
            filters=command(BotCommands.BotSetCommand, case_sensitive=True)
            & CustomFilters.sudo,
        )
    )
    TgClient.bot.add_handler(
        CallbackQueryHandler(
            edit_bot_settings, filters=regex("^botset") & CustomFilters.sudo
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            authorize,
            filters=command(BotCommands.AuthorizeCommand, case_sensitive=True)
            & CustomFilters.sudo,
        )
    )

    TgClient.bot.add_handler(
        MessageHandler(
            unauthorize,
            filters=command(BotCommands.UnAuthorizeCommand, case_sensitive=True)
            & CustomFilters.sudo,
        )
    )

    TgClient.bot.add_handler(
        MessageHandler(
            add_sudo,
            filters=command(BotCommands.AddSudoCommand, case_sensitive=True)
            & CustomFilters.sudo,
        )
    )

    TgClient.bot.add_handler(
        MessageHandler(
            remove_sudo,
            filters=command(BotCommands.RmSudoCommand, case_sensitive=True)
            & CustomFilters.sudo,
        )
    )

    TgClient.bot.add_handler(
        MessageHandler(
            broadcast,
            filters=command(BotCommands.BroadcastCommand, case_sensitive=True)
            & CustomFilters.sudo,
        )
    )

    TgClient.bot.add_handler(
        MessageHandler(
            start,
            filters=command(BotCommands.StartCommand, case_sensitive=True),
        )
    )

    TgClient.bot.add_handler(
        MessageHandler(
            log,
            filters=command(BotCommands.LogCommand, case_sensitive=True)
            & CustomFilters.sudo,
        )
    )

    TgClient.bot.add_handler(
        MessageHandler(
            restart_bot,
            filters=command(BotCommands.RestartCommand, case_sensitive=True)
            & CustomFilters.sudo,
        )
    )

    TgClient.bot.add_handler(
        CallbackQueryHandler(
            confirm_restart,
            filters=regex("^botrestart") & CustomFilters.sudo,
        )
    )

    TgClient.bot.add_handler(
        MessageHandler(
            restart_sessions,
            filters=command(BotCommands.RestartSessionsCommand, case_sensitive=True)
            & CustomFilters.sudo,
        )
    )

    TgClient.bot.add_handler(
        MessageHandler(
            verified(ping),
            filters=command(BotCommands.PingCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )

    TgClient.bot.add_handler(
        MessageHandler(
            verified(poster),
            filters=command(BotCommands.PosterCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )

    TgClient.bot.add_handler(
        MessageHandler(
            verified(bypass),
            filters=command(BotCommands.BypassCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )

    TgClient.bot.add_handler(
        MessageHandler(
            verified(tmdb),
            filters=command(BotCommands.TmdbCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )

    TgClient.bot.add_handler(
        MessageHandler(
            verified(imdb_search),
            filters=command(BotCommands.ImdbCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )

    TgClient.bot.add_handler(
        MessageHandler(
            verified(anime_command),
            filters=command(BotCommands.AnimeCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )

    TgClient.bot.add_handler(
        MessageHandler(
            verified(character_command),
            filters=command(BotCommands.CharacterCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )

    TgClient.bot.add_handler(
        MessageHandler(
            verified(manga_command),
            filters=command(BotCommands.MangaCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )

    TgClient.bot.add_handler(
        MessageHandler(
            verified(animehelp_command),
            filters=command(BotCommands.AnimeHelpCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )

    TgClient.bot.add_handler(
        CallbackQueryHandler(anilist_callback, filters=regex("^anime"))
    )

    TgClient.bot.add_handler(
        CallbackQueryHandler(character_callback, filters=regex("^cha"))
    )

    TgClient.bot.add_handler(
        CallbackQueryHandler(imdb_callback, filters=regex("^imdb"))
    )

    TgClient.bot.add_handler(
        MessageHandler(
            verified(bot_help),
            filters=command(BotCommands.HelpCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )

    TgClient.bot.add_handler(
        MessageHandler(
            verified(bot_stats),
            filters=command(BotCommands.StatsCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )

    TgClient.bot.add_handler(
        CallbackQueryHandler(stats_pages, filters=regex("^stats"))
    )

    TgClient.bot.add_handler(
        CallbackQueryHandler(log_cb, filters=regex("^log"))
    )

    TgClient.bot.add_handler(
        CallbackQueryHandler(start_cb, filters=regex("^start"))
    )

    if Config.SET_COMMANDS:
        global BOT_COMMANDS

        def insert_at(d, k, v, i):
            return dict(list(d.items())[:i] + [(k, v)] + list(d.items())[i:])

        await TgClient.bot.set_bot_commands(
            [
                BotCommand(
                    cmds[0] if isinstance(cmds, list) else cmds,
                    description,
                )
                for cmd, description in BOT_COMMANDS.items()
                for cmds in [getattr(BotCommands, f"{cmd}Command", None)]
                if cmds is not None
            ]
        )
