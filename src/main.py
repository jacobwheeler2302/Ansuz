#imports
import os
import discord
from discord.ext import commands
from dotenv import load_dotenv
from discord import app_commands
from src.automod.engine import AutoModEngine
from src.dev import new_server, notify_dev, leave_server

# Configuration
load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True


#bot setup
class Ansuz(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.automod = AutoModEngine(self)

    async def setup_hook(self):
        await self.load_extension("src.commands.general")
        await self.load_extension("src.commands.admin")
        await self.load_extension("src.commands.role")
        await self.load_extension("src.commands.automod")

        await self.tree.sync()

bot = Ansuz()

#prompt owner to run /setup command
@bot.event
async def on_guild_join(guild: discord.Guild):
    owner = guild.owner or await bot.fetch_user(guild.owner_id)
    await new_server(bot, guild)
    if owner:
        try:
           await owner.send(
            f"Thanks for adding Ansuz to **{guild.name}**!\n\n"
            "To get started, run `/setup` in your server to configure "
            "your moderation logs and other server settings.\n\n"
            "**Important:** Make sure the Ansuz role is positioned "
            "above any roles you want the bot to manage.\n\n"
            "If you have any feedback or problems, please let me know [here](https://github.com/jacobwheeler2302/Ansuz/issues)")

        except discord.Forbidden:
            print(f"Couldn't DM the owner of {guild.name}.")

#prompt owner to leave feedback
@bot.event
async def on_guild_remove(guild: discord.Guild):
    owner = guild.owner or await bot.fetch_user(guild.owner_id)
    await leave_server(bot, guild)
    if owner:
        try:
           await owner.send(
                f"Ansuz has been removed from **{guild.name}**.\n\n"
                f"Sorry to see that Ansuz didn't fulfil your needs.\n\n"
                "If you wouldn't mind, please leave some feedback "
                "[Feedback](https://github.com/jacobwheeler2302/Ansuz/issues).\n\n"
                "Have a good day!")

        except discord.Forbidden:
            print(f"Couldn't DM the owner of {guild.name}.")

#events
@bot.event
async def on_ready():
    print(f"Ansuz is online as {bot.user}!")
    await notify_dev(bot)

#hadling errors
@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        message = "You don't have permission to use this command."

    elif isinstance(error, app_commands.BotMissingPermissions):
        message = "I don't have the required permissions to do that."

    else:
        print(f"Slash command error: {error}")
        message = "An unexpected error occurred."

    if interaction.response.is_done():
        await interaction.followup.send(message, ephemeral=True)
    else:
        await interaction.response.send_message(message, ephemeral=True)

#look at messages being sent
@bot.event
async def on_message(message: discord.Message):
    await bot.automod.process_message(message)
    
#look at edited messages
@bot.event
async def on_message_edit(before: discord.Message, after: discord.Message):
    await bot.automod.process_message(after)

#run bot
bot.run(TOKEN)