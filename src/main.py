# Imports
import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

# Configuration
load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True


# Bot setup
class Ansuz(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)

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
    owner = guild.owner

    if owner:
        try:
            await owner.send(
                f"Thanks for adding Ansuz to **{guild.name}**!\n\n"
                "To get started, run `/setup` in your server "
                "to configure your admin log channel."
            )
        except discord.Forbidden:
            print(f"Couldn't DM the owner of {guild.name}.")

# Events
@bot.event
async def on_ready():
    print(f"Ansuz is online as {bot.user}!")


# Run bot
bot.run(TOKEN)