import discord
from discord import app_commands
from discord.ext import commands
from datetime import datetime, timedelta, timezone
from src.config import set_log_channel, add_warning, get_warnings, reset_database, remove_warning
from src.mod_logging import log_moderation

no_permissions = "I do not have permission to do that right now."
OWNER_ID = 944788662296670208

#reset buttons
class ResetView(discord.ui.View):
    async def on_timeout(self):
        self.clear_items()

#defining outranking for commands
async def outranks(interaction: discord.Interaction, member: discord.Member) -> bool:
    if interaction.user.id == interaction.guild.owner_id or interaction.user.top_role > member.top_role:
        return True
    await interaction.response.send_message("You can't moderate someone with an equal or higher role.", ephemeral=True)
    return False

class Admin(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    #choose the channel for logging
    @app_commands.command(name="setup", description="Configure Ansuz for this server")
    @app_commands.default_permissions(administrator=True)
    @app_commands.checks.has_permissions(administrator=True)
    async def setup(self, interaction: discord.Interaction, channel: discord.TextChannel):

        permissions = channel.permissions_for(interaction.guild.me)

        if not permissions.view_channel or not permissions.send_messages:
            await interaction.response.send_message("I need permission to view and send messages in that channel.", ephemeral=True)
            return

        set_log_channel(interaction.guild.id, channel.id)

        await interaction.response.send_message(f"Successfully configured {channel.mention} as the admin log channel!", ephemeral=False)

    #delete x no of messages in the last x minutes for x user (all optional)
    @app_commands.command(name="purge", description="Delete all messages in the last x minutes or delete the last x messages")
    @app_commands.default_permissions(manage_messages=True)
    @app_commands.checks.has_permissions(manage_messages=True)
    async def purge(self, interaction: discord.Interaction, member: discord.Member = None, amount: int = None, minutes: int = None):
        
        await interaction.response.defer(ephemeral=True)
        now = datetime.now(timezone.utc)

        if (minutes is not None and minutes < 1) or (amount is not None and amount < 1):
            await interaction.followup.send("Not a valid number. Try again.", ephemeral=True)
            return

        purge_options = {"limit": amount, "bulk": True, "oldest_first": False}

        if minutes is not None:
            purge_options["after"] = now - timedelta(minutes=minutes)

        if member is not None:
            def check_user(message):
                return message.author.id == member.id
            purge_options["check"] = check_user

        try:
            deleted = await interaction.channel.purge(**purge_options)
            await log_moderation(guild=interaction.guild, action="Purge", moderator=interaction.user, target=member, reason=f"{interaction.user.mention} deleted {len(deleted)} messages")
            await interaction.followup.send(f"{interaction.user.mention} deleted {len(deleted)} messages.")

        except discord.Forbidden:
            await interaction.followup.send(no_permissions, ephemeral=True)

    #kick specified user for reason
    @app_commands.command(name="kick", description="Kick specified user from the server")
    @app_commands.default_permissions(kick_members=True)
    @app_commands.checks.has_permissions(kick_members=True)
    async def kick(self, interaction: discord.Interaction, member: discord.Member, reason: str):
        if not await outranks(interaction, member):
            await interaction.response.send_message("You do not have permission to do that", ephemeral=True)
            return
        try:
            await member.kick(reason=reason)
            await log_moderation(guild=interaction.guild, action="Kick", moderator=interaction.user, target=member, reason=reason)
            await interaction.response.send_message(f"{interaction.user.mention} successfully kicked {member.mention}.\nReason: {reason}")
        except discord.Forbidden:
            await interaction.response.send_message(no_permissions, ephemeral=True)
    
    #ban specified user for reason
    @app_commands.command(name="ban", description="Ban specified user from the server")
    @app_commands.default_permissions(ban_members=True)
    @app_commands.checks.has_permissions(ban_members=True)
    async def ban(self, interaction: discord.Interaction, member: discord.Member, reason: str):
        if not await outranks(interaction, member):
            await interaction.response.send_message("You do not have permission to do that", ephemeral=True)
            return
        try:
            await member.ban(reason=reason)
            await log_moderation(guild=interaction.guild, action="Ban", moderator=interaction.user, target=member, reason=reason)
            await interaction.response.send_message(f"{interaction.user.mention} sucessfully banned {member.mention}.\nReason: {reason}")
        except discord.Forbidden:
            await interaction.response.send_message(no_permissions, ephemeral=True)

    #unban specified user for reason
    @app_commands.command(name="unban", description="Uban specified user from the server")
    @app_commands.default_permissions(ban_members=True)
    @app_commands.checks.has_permissions(ban_members=True)
    async def unban(self, interaction: discord.Interaction, user_id: str, reason: str):
        try:
            user = await interaction.guild.fetch_ban(discord.Object(id=int(user_id)))
            await interaction.guild.unban(user.user, reason=f"Unbanned by {interaction.user}")
            await interaction.response.send_message(f"Successfully unbanned {user.user.mention}!", ephemeral=False)
            await log_moderation(guild=interaction.guild, action="Unban", moderator=interaction.user, target=user.user, reason=reason)
        except discord.NotFound:
            await interaction.response.send_message("That user isn't banned from this server.", ephemeral=True)
        return

    #warn specified user for reason
    @app_commands.command(name="warn", description="Warn specified user for reason")
    @app_commands.default_permissions(moderate_members=True)
    @app_commands.checks.has_permissions(moderate_members=True)
    async def warn(self, interaction: discord.Interaction, member: discord.Member, reason: str):
        if not await outranks(interaction, member):
            await interaction.response.send_message("You do not have permission to do that", ephemeral=True)
            return

        warning_id = add_warning(guild_id=interaction.guild.id, user_id=member.id, moderator_id=interaction.user.id, reason=reason)
        
        await log_moderation(guild=interaction.guild, action="Warn", moderator=interaction.user, target=member, reason=reason)

        await interaction.response.send_message(f"Successfully warned {member.mention}.\n Reason: {reason}.\n Warning ID: {warning_id}", ephemeral=False)

    #view warnings for specified user
    @app_commands.command(name="warnings", description="View the warnings of a speceified user")
    @app_commands.default_permissions(moderate_members=True)
    @app_commands.checks.has_permissions(moderate_members=True)
    async def warnings(self, interaction: discord.Interaction, member: discord.Member):
        warnings = get_warnings(guild_id=interaction.guild_id, user_id=member.id)

        if not warnings:
            await interaction.response.send_message(f"{member.mention} has no warnings.", ephemeral=True)
            return

        embed = discord.Embed(title=f"Warnings for {member}", color=discord.Color.orange())

        for warning_id, moderator_id, reason, timestamp in warnings[:10]:
            date = discord.utils.format_dt(datetime.fromisoformat(timestamp), style="f")
            if len(reason) > 300:
                reason = reason[:297] + "..."
        embed.add_field(name=f"Warning #{warning_id}", value=f"**Reason:** {reason}\n**Moderator:** <@{moderator_id}>\n**Date:** {date}", inline=False)

        embed.set_footer(text=f"Showing {min(len(warnings), 10)} of {len(warnings)} warnings")

        await interaction.response.send_message(embed=embed)
   
    #COMPLETELY RESET THE BOT
    @app_commands.command(name="reset", description="Completely reset Ansuz's database")
    async def reset(self, interaction: discord.Interaction):

        if interaction.user.id != OWNER_ID:
            await interaction.response.send_message("You aren't allowed to use this command.", ephemeral=True)
            return

        view = ResetView(timeout=30)

        confirm_button = discord.ui.Button(label="Confirm Reset", style=discord.ButtonStyle.danger)

        cancel_button = discord.ui.Button(label="Cancel", style=discord.ButtonStyle.secondary)

        async def cancel_callback(interaction: discord.Interaction):
            if interaction.user.id != OWNER_ID:
                await interaction.response.send_message("You aren't authorised to do this.", ephemeral=True)
                return

            await interaction.response.edit_message(content="Reset cancelled.", view=None)

        async def confirm_callback(interaction: discord.Interaction):
            if interaction.user.id != OWNER_ID:
                await interaction.response.send_message("You aren't authorised to do this.", ephemeral=True)
                return

            reset_database()

            await interaction.response.edit_message(content="Ansuz has been completely reset.", view=None)

        confirm_button.callback = confirm_callback
        cancel_button.callback = cancel_callback

        view.add_item(confirm_button)
        view.add_item(cancel_button)

        await interaction.response.send_message("⚠️ **Are you absolutely sure?**\n This will permanently delete ALL server configurations and warning records across every server.", view=view, ephemeral=True)

    #remove warn from specified user
    @app_commands.command(name="unwarn", description="Unwarn specified user for reason")
    @app_commands.default_permissions(moderate_members=True)
    @app_commands.checks.has_permissions(moderate_members=True)
    async def unwarn(self, interaction: discord.Interaction, warning_id: int):
        result = remove_warning(guild_id=interaction.guild.id, warning_id=warning_id)

        if result is None:
            await interaction.response.send_message("That warning ID doesn't exist in this server.", ephemeral=True)
            return

        user_id, warning_reason = result

        user = await interaction.client.fetch_user(user_id)

        await log_moderation(guild=interaction.guild, action="Warning Removed", moderator=interaction.user, target=user, reason=f"Original warning: {warning_reason}\nWarning ID: {warning_id}")

        await interaction.response.send_message(f"Successfully removed warning `{warning_id}` from {user.mention}.", ephemeral=False)

    #timeout specified user for reason
    @app_commands.command(name="timeout", description="Timeout specified user for reason")
    @app_commands.default_permissions(moderate_members=True)
    @app_commands.checks.has_permissions(moderate_members=True)
    async def timeout(self, interaction: discord.Interaction, member: discord.Member,  minutes: int, reason: str = "No reason provided"):
        duration = timedelta(minutes=minutes)

        if not await outranks(interaction, member):
            await interaction.response.send_message("You do not have permission to do that", ephemeral=True)
            return

        if minutes <= 0:
            await interaction.response.send_message("Duration must be greater than 0 minutes.", ephemeral=True)
            return

        if minutes > 40320:
            await interaction.response.send_message("Timeout cannot exceed 28 days.", ephemeral=True)
            return
        try:
            await member.timeout(duration, reason=reason)
            await log_moderation(guild=interaction.guild, action=f"Timeout for {minutes} minute/s", moderator=interaction.user, target=member, reason=reason)
            await interaction.response.send_message(f"{interaction.user.mention} succesfully timed out {member.mention} for {minutes} minutes.\nReason: {reason}")
        except discord.Forbidden:
            await interaction.response.send_message(no_permissions, ephemeral=True)

    #remove timeout for specified user
    @app_commands.command(name="untimeout", description="Untimeout specified user")
    @app_commands.default_permissions(moderate_members=True)
    @app_commands.checks.has_permissions(moderate_members=True)
    async def untimeout(self, interaction: discord.Interaction, member: discord.Member, reason: str = "No reason provided"):
        try:
            await member.timeout(None, reason=reason)
            await log_moderation(guild=interaction.guild, action=f"Untimeout", moderator=interaction.user, target=member, reason=reason)
            await interaction.response.send_message(f"{interaction.user.mention} succesfully untimedout out {member.mention}.\nReason: {reason}")
        except discord.Forbidden:
            await interaction.response.send_message(no_permissions, ephemeral=True)
    
    #lock specified channel
    @app_commands.command(name="lock", description="Lock the current channel")
    @app_commands.default_permissions(manage_channels=True)
    @app_commands.checks.has_permissions(manage_channels=True)
    async def lock(self, interaction: discord.Interaction, channel: discord.TextChannel | None = None):
        target_channel = channel or interaction.channel

        overwrite = target_channel.overwrites_for(interaction.guild.default_role)
        overwrite.send_messages = False

        try:
            await target_channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)
        
        except discord.Forbidden:
            await interaction.response.send_message(no_permissions, ephemeral=True)
            return

        await interaction.response.send_message(f"Successfully locked {target_channel.mention}", ephemeral=True)
        await log_moderation(guild=interaction.guild, action="Channel Locked", moderator=interaction.user, target=None, reason=f"Channel: {target_channel.mention} (`{target_channel.id}`)")

    #unlock specified channel
    @app_commands.command(name="unlock", description="Unlock the current channel")
    @app_commands.default_permissions(manage_channels=True)
    @app_commands.checks.has_permissions(manage_channels=True)
    async def unlock(self, interaction: discord.Interaction, channel: discord.TextChannel | None = None):
        target_channel = channel or interaction.channel

        overwrite = target_channel.overwrites_for(interaction.guild.default_role)
        overwrite.send_messages = None

        try:
            await target_channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)

        except discord.Forbidden:
            await interaction.response.send_message(no_permissions, ephemeral=True)
            return

        await interaction.response.send_message(f"Successfully unlocked {target_channel.mention}", ephemeral=True)
        await log_moderation(guild=interaction.guild, action="Channel Unlocked", moderator=interaction.user, target=None, reason=f"Channel: {target_channel.mention} (`{target_channel.id}`)")
 
    #set the slowmode - 0 is none
    @app_commands.command(name="slowmode", description="Set the slowmode of a channel (0 disables slowmode)")
    @app_commands.default_permissions(manage_channels=True)
    @app_commands.checks.has_permissions(manage_channels=True)
    async def slowmode(self, interaction: discord.Interaction, seconds: int, channel: discord.TextChannel = None):

        if channel is None:
            channel = interaction.channel

        if seconds < 0:
            await interaction.response.send_message("Duration cannot be negative.", ephemeral=True)
            return

        if seconds > 21600:
            await interaction.response.send_message("Duration cannot exceed 21600 seconds (6 hours).", ephemeral=True)
            return

        try:
            await channel.edit(slowmode_delay=seconds)

            action = "Slowmode Disabled" if seconds == 0 else "Slowmode"

            await log_moderation(guild=interaction.guild, action=action, moderator=interaction.user, target=None, reason=f"Slowmode for {channel.mention} set to {seconds} seconds.")

            if seconds == 0:
                await interaction.response.send_message(f"Successfully disabled slowmode in {channel.mention}.")
            else:
                await interaction.response.send_message(f"Successfully set slowmode in {channel.mention} to {seconds} seconds.")

        except discord.Forbidden:
            await interaction.response.send_message(no_permissions, ephemeral=True)

    #create the role group
    role_group = app_commands.Group(name="role", description="Manage server roles")

    #add role to user - subcommand
    @role_group.command(name="add", description="Give a member a role")
    @app_commands.default_permissions(manage_roles=True)
    @app_commands.checks.has_permissions(manage_roles=True)
    async def role_add(self, interaction: discord.Interaction, member: discord.Member, role: discord.Role):
        if role in member.roles:
            await interaction.response.send_message(f"{member} already has {role.name}", ephemeral=True)
            return

        if interaction.user.id != interaction.guild.owner_id:
            if role >= interaction.guild.me.top_role:
                await interaction.response.send_message("I cannot assign a role equal to or higher than my highest role.", ephemeral=True)
                return

            if role >= interaction.user.top_role:
                await interaction.response.send_message("You cannot assign a role equal to or higher than your highest role.", ephemeral=True)
                return

        try:
            await member.add_roles(role)
        except discord.Forbidden:
            await interaction.response.send_message(no_permissions, ephemeral=True)
            return

        await interaction.response.send_message(f"{interaction.user.mention} successfully gave {member.mention} the role{role.mention}", allowed_mentions=discord.AllowedMentions.none())
        await log_moderation(guild=interaction.guild, action="Role Added", moderator=interaction.user, target=member, reason=f"Assigned {role.mention} to {member.mention}")

    #view info about role - subcommand
    @role_group.command(name="info", description="View information about a role")
    @app_commands.default_permissions(manage_roles=True)
    @app_commands.checks.has_permissions(manage_roles=True)
    async def role_view(self, interaction: discord.Interaction, role: discord.Role):
        embed = discord.Embed(
            title=f"Information about {role.name}",
            description=f"Here is the information on {role.name}",
            color=role.color if role.color.value else discord.Color.blurple()
        )

        role_info = {
            "Role Name": role.mention,
            "Role ID": role.id,
            "Role Colour": str(role.color),
            "Role Position": role.position,
            "Role Created": discord.utils.format_dt(role.created_at, style="R"),
            "Members": len(role.members),
            "Hoisted": "Yes" if role.hoist else "No",
            "Managed": "Yes" if role.managed else "No",
            "Role Mentionable Setting": "Enabled" if role.mentionable else "Disabled",
            "Assignable": "Yes" if role.is_assignable() else "No"
        }

        for name, value in role_info.items():
            embed.add_field(name=name, value=value, inline=True)

        # Get enabled permissions
        permissions = [permission.replace("_", " ").title() for permission, enabled in role.permissions if enabled]

        permission_list = "\n".join(permissions) if permissions else "No permissions"

        embed.add_field(name=f"Permissions ({len(permissions)})", value=permission_list[:1024], inline=False)

        embed.set_footer(text=f"Role ID: {role.id}")

        await interaction.response.send_message(embed=embed, allowed_mentions=discord.AllowedMentions.none())

    #remove role from user - subcommand
    @role_group.command(name="remove", description="Remove a role from a member")
    @app_commands.default_permissions(manage_roles=True)
    @app_commands.checks.has_permissions(manage_roles=True)
    async def role_remove(self, interaction: discord.Interaction, member: discord.Member, role: discord.Role):
        if role not in member.roles:
            await interaction.response.send_message(f"{member} does not have {role.name}", ephemeral=True)
            return

        if interaction.user.id != interaction.guild.owner_id:
            if role >= interaction.guild.me.top_role:
                await interaction.response.send_message("I cannot remove a role equal to or higher than my highest role.", ephemeral=True)
                return

            if role >= interaction.user.top_role:
                await interaction.response.send_message("You cannot remove a role equal to or higher than your highest role.", ephemeral=True)
                return

        try:
            await member.remove_roles(role)
        except discord.Forbidden:
            await interaction.response.send_message(no_permissions, ephemeral=True)
            return

        await interaction.response.send_message(f"{interaction.user.mention} successfully removed {role.mention} from {member.mention}", allowed_mentions=discord.AllowedMentions.none())
        await log_moderation(guild=interaction.guild, action="Role Removed", moderator=interaction.user, target=member, reason=f"Removed {role.mention} from {member.mention}")
    
    #create a role - subcommand
    @role_group.command(name="create", description="Create a new server role")
    @app_commands.default_permissions(manage_roles=True)
    @app_commands.checks.has_permissions(manage_roles=True)
    async def role_create(self, interaction: discord.Interaction, name: str, colour: str = None, mentionable: bool = False, hoistable: bool = False):
        try:
            role = await interaction.guild.create_role(name=name, colour=discord.Colour.from_str(colour) if colour else discord.Colour.default(), mentionable=mentionable, hoist=hoistable)

        except discord.Forbidden:
            await interaction.response.send_message(no_permissions , ephemeral=True)
            return

        await interaction.response.send_message(f"{interaction.user.mention} successfully created {role.mention}", allowed_mentions=discord.AllowedMentions.none())
        await log_moderation(guild=interaction.guild, action="Role Created", moderator=interaction.user, target=None, reason=f"Created a new role: {role.mention}")

    #delete a role - subcommand
    @role_group.command(name="delete", description="Delete a server role")
    @app_commands.default_permissions(manage_roles=True)
    @app_commands.checks.has_permissions(manage_roles=True)
    async def role_delete(self, interaction: discord.Interaction, role: discord.Role):
        role_name = role.name

        if interaction.user.id != interaction.guild.owner_id:
            if role >= interaction.guild.user.top_role:
                await interaction.response.send_message("You cannot remove a role equal to or higher than your highest role.", ephemeral=True)
                return

        try:
            await role.delete()

        except discord.Forbidden:
            await interaction.response.send_message(no_permissions, ephemeral=True)
            return

        await interaction.response.send_message(f"{interaction.user.mention} successfully deleted the role {role_name}", allowed_mentions=discord.AllowedMentions.none())
        await log_moderation(guild=interaction.guild, action="Role Deleted", moderator=interaction.user, target=None, reason=f"Deleted a role: {role_name}")


    #handles missing permissions for the user
    async def cog_app_command_error(self, interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.MissingPermissions):
            await interaction.response.send_message("You don't have the required permissions to use this command.", ephemeral=True)


async def setup(bot):
    await bot.add_cog(Admin(bot))
