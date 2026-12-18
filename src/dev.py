import discord
from src.utils import format_timestamp
from datetime import datetime, timezone

async def send_dev_notification(bot, message: str):
    try:
        dev = await bot.fetch_user(944788662296670208)
        await dev.send(message)

    except discord.Forbidden:
        print("Unable to DM developer.")

    except discord.HTTPException as e:
        print(f"Developer notification failed: {e}")

#notify me when the bot reconnects
async def notify_dev(bot):
    await send_dev_notification(bot, "Ansuz is now live again.")

#notify me when the bot connects to a new server
async def new_server(bot, guild: discord.Guild):
    date = format_timestamp(datetime.now(timezone.utc))
    member_count = guild.member_count if guild.member_count is not None else "Unknown"
    owner = guild.owner
    owner_name = str(owner) if owner else "Unknown"
    await send_dev_notification(bot,
        f"Ansuz has been added to a new server.\n"
        f"Server name: `{guild.name}`\n"
        f"Server ID: `{guild.id}`\n"
        f"Owner: `{owner_name}`\n"
        f"Member count: ~`{member_count}`\n"
        f"Time: {date}")

#notify me when the bot leaves a server
async def leave_server(bot, guild: discord.Guild):
    date = format_timestamp(datetime.now(timezone.utc))
    member_count = guild.member_count if guild.member_count is not None else "Unknown"
    owner = guild.owner
    owner_name = str(owner) if owner else "Unknown"
    await send_dev_notification(bot,
        f"Ansuz has been removed from a server.\n"
        f"Server name: `{guild.name}`\n"
        f"Server ID: `{guild.id}`\n"
        f"Owner: `{owner_name}`\n"
        f"Member count: ~`{member_count}`\n"
        f"Time: {date}")