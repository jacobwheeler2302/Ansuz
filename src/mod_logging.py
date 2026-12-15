import discord
# pyrefly: ignore[missing-import]
from src.config import get_log_channel
import logging

logger = logging.getLogger(__name__)

async def log_moderation(guild: discord.Guild, action: str, moderator: discord.Member | discord.ClientUser, target: discord.Member | discord.User | None, reason: str):
    channel_id = get_log_channel(guild.id)

    if channel_id is None:
        return
    
    channel = guild.get_channel(channel_id)

    if channel is None:
        return
    
    if target is None:
        target_display = "N/A"
    else:
        target_display = f"{target.mention}\n\n`{target.id}`"

    embed = discord.Embed(title=f"Moderation: {action}", color=discord.Color.orange(), timestamp=discord.utils.utcnow())

    embed.add_field(name="Target", value=target_display, inline=True)
    embed.add_field(name="Moderator", value=moderator.mention, inline=True)
    embed.add_field(name="Reason", value=reason, inline=False)

    try:
        await channel.send(embed=embed, allowed_mentions=discord.AllowedMentions.none())
    except discord.Forbidden:
        logger.warning("Ansuz doesn't have permission to send moderation logs.")
    except discord.HTTPException as error:
        logger.error("Failed to send moderation log: %s", error)

