import discord
from src.config import get_automod_settings, is_automod_exempt


class AutoModEngine:
    def __init__(self, bot: discord.Client):
        self.bot = bot

    #retrieve all AutoMod settings for a server
    def get_settings(self, guild_id: int):
        return get_automod_settings(guild_id)

    #retrieve only enabled AutoMod filters
    def get_enabled_filters(self, guild_id: int):
        settings = self.get_settings(guild_id)

        return {feature: config for feature, config in settings.items() if config["enabled"]}

    #check whether a member is exempt from AutoMod
    def is_exempt(self, member: discord.Member):
        role_ids = [role.id for role in member.roles]

        return is_automod_exempt(member.guild.id, member.id, role_ids)
