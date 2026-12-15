import discord
from discord import app_commands
from discord.ext import commands
from src.config import get_automod_settings


class AutoMod(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    automod_group = app_commands.Group(name="automod", description="Configure Ansuz AutoModeration")

   
    @automod_group.command(name="status", description="View AutoModeration settings")
    @app_commands.default_permissions(manage_guild=True)
    @app_commands.checks.has_permissions(manage_guild=True)
    async def automod_status(self, interaction: discord.Interaction):

        settings = get_automod_settings(interaction.guild_id)

        embed = discord.Embed(title="AutoModeration Status", description="Current AutoModeration configuration", color=discord.Color.blurple())

        for feature, config in settings.items():
            status = "Enabled" if config["enabled"] else "Disabled"

            value = (
                f"**Status:** {status}\n"
                f"**Threshold:** {config['threshold']}\n"
                f"**Interval:** {config['interval_seconds']} seconds"
            )

            embed.add_field(name=config.get("name", feature.replace("_", " ").title()), value=value, inline=True)

        await interaction.response.send_message(embed=embed, ephemeral=True)



async def setup(bot: commands.Bot):
    await bot.add_cog(AutoMod(bot))
