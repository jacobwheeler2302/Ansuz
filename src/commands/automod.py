import discord
from discord import app_commands
from discord.ext import commands
from src.config import get_automod_settings, add_blocked_word, get_blocked_words, remove_blocked_word
# pyrefly: ignore[missing-import]
from src.automod.views import AutoModMainView


class AutoMod(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    automod_group = app_commands.Group(name="automod", description="Configure Ansuz AutoModeration")

    #show the status of all the settings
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

    @app_commands.choices(match_type=[app_commands.Choice(name="Contains", value="contains"), app_commands.Choice(name="Exact", value="exact")])

    #add a word to the blocklist
    @automod_group.command(name="addword", description="Add a word to the blocked words list")
    @app_commands.default_permissions(manage_guild=True)
    @app_commands.checks.has_permissions(manage_guild=True)
    async def automod_addword(self, interaction: discord.Interaction, word: str, match_type: app_commands.Choice[str]):
        guild_id = interaction.guild.id

        add_blocked_word(guild_id, word, match_type=match_type.value)
        await interaction.response.send_message(f"Successfully added `{word}` to the blocked words list using filter type `{match_type.value}`")

    #view blocked words list 
    @automod_group.command(name="view", description="View the list of blocked words")
    @app_commands.default_permissions(manage_guild=True)
    @app_commands.checks.has_permissions(manage_guild=True)
    async def automod_view(self, interaction: discord.Interaction):
        guild_id = interaction.guild.id
        words = get_blocked_words(guild_id)

        embed = discord.Embed(title="AutoModeration Blocked Words", description="Current blocked words in this server", colour=discord.Color.blurple())

        if not words:
            embed.description = "There are currently no blocked words in this server. Run /automod addword [word] to add a word."

        else:
            for word_id, word, match_type in words:
                embed.add_field(name=f"ID: {word_id} - {word}", value=f"**Match Type:** {match_type.title()}", inline=True)

        await interaction.response.send_message(embed=embed, ephemeral=True)

    #remove a word from the blocklist
    @automod_group.command(name="removeword", description="Remove a word from the blocked words list")
    @app_commands.default_permissions(manage_guild=True)
    @app_commands.checks.has_permissions(manage_guild=True)
    async def automod_removeword(self, interaction: discord.Interaction, word: str):
        guild_id = interaction.guild.id

        remove_blocked_word(guild_id, word)
        await interaction.response.send_message(f"Succesfully removed `{word}` from the blocked words list")

    #open the menu
    @automod_group.command(name="menu", description="Open the AutoModeration menu")
    @app_commands.default_permissions(manage_guild=True)
    @app_commands.checks.has_permissions(manage_guild=True)
    async def automod_menu(self, interaction: discord.Interaction):
        embed = discord.Embed(title="Ansuz AutoModeration", description="Configure and manage your server's AutoModeration.", color=discord.Color.blurple())

        await interaction.response.send_message(embed=embed, view=AutoModMainView(), ephemeral=True)




async def setup(bot: commands.Bot):
    await bot.add_cog(AutoMod(bot))
