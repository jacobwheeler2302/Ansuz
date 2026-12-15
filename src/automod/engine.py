import discord
from discord.ext import commands
from src.config import (get_automod_settings, is_automod_exempt, add_automod_log)
# pyrefly: ignore[missing-import]
from src.automod.message import MessageDetector
# pyrefly: ignore[missing-import]
from src.automod.actions import AutoModActions
from src.mod_logging import log_moderation


class AutoModEngine:

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.detector = MessageDetector()
        self.actions = AutoModActions(bot)

    #retrieve all AutoMod settings
    def get_settings(self, guild_id: int):
        return get_automod_settings(guild_id)

    #retrieve enabled filters
    def get_enabled_filters(self, guild_id: int):
        settings = self.get_settings(guild_id)

        return {feature: config for feature, config in settings.items() if config["enabled"]}

    #check exemptions
    def is_exempt(self, member: discord.Member):
        role_ids = [role.id for role in member.roles]

        return is_automod_exempt(member.guild.id, member.id, role_ids)

    #process a message
    async def process_message(self, message: discord.Message):

        if message.guild is None:
            return

        if not isinstance(message.author, discord.Member):
            return

        member = message.author

        #ignore bots and exempt members
        if member.bot or self.is_exempt(member):
            return

        #get enabled filters
        filters = self.get_enabled_filters(message.guild.id)

        if not filters:
            return

        #detect violations
        violations = self.detector.detect(message, filters)

        if not violations:
            return

        #handle the first violation
        violation = violations[0]

        feature = violation["filter"]
        reason = violation["reason"]
        config = filters[feature]

        action = config["action"]
        success = False

        #DELETE
        if action == "delete":
            success = await self.actions.delete_message(message)

        #WARN
        elif action == "warn":
            success = await self.actions.warn_member(member, reason)

        #TIMEOUT
        elif action == "timeout":
            duration = config["settings"].get(
                "timeout_seconds", 300
            )

            success = await self.actions.timeout_member(member, duration, reason)

        #LOG ONLY
        elif action == "log":
            success = True

        #record successful actions
        if success:
            add_automod_log(guild_id=message.guild.id, user_id=member.id, feature=feature, action=action, reason=reason)

            #delete and log-only actions need their own moderation log
            if action in ("delete", "log"):
                if self.bot.user is not None:
                    await log_moderation(guild=message.guild, action=f"AutoMod {action.title()}", moderator=self.bot.user, target=member, reason=reason)
