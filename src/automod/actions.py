import discord
from discord.ext import commands
from src.config import add_warning
from datetime import timedelta


class AutoModActions:
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    #delete a message
    async def delete_message(self, message: discord.Message):
        try:
            await message.delete()
            return True
        except (discord.Forbidden, discord.HTTPException):
            return False

    #warn a user
    async def warn_member(self, member: discord.Member, reason: str):
        if self.bot.user is None:
            return False

        warning_id = add_warning(guild_id=member.guild.id, user_id=member.id, moderator_id=self.bot.user.id, reason=reason)

        try:
            await member.send(f"You have received an AutoMod warning in **{member.guild.name}**.\n" f"**Reason:** {reason}\n" f"**Warning ID:** {warning_id}")
        except discord.Forbidden:
            pass

        return True

    #timeout a user
    async def timeout_member(self, member: discord.Member, duration: int, reason: str):
        try:
            await member.timeout(discord.utils.utcnow() + timedelta(seconds=duration), reason=reason)
        except (discord.Forbidden, discord.HTTPException):
            return False

        try:
            await member.send(f"You have received an AutoMod timeout in **{member.guild.name}**.\n" f"**Duration:** {duration} seconds\n" f"**Reason:** {reason}")
        except discord.Forbidden:
            pass

        return True
