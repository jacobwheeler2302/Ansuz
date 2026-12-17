import discord
from discord import app_commands
from discord.ext import commands
from src.mod_logging import log_moderation
from src.utils import format_timestamp

no_permissions = "I do not have permission to do that right now."


class Role(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    #create the role command group
    role_group = app_commands.Group(name="role", description="Manage server roles")

    #add role to user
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

        await interaction.response.send_message(f"{interaction.user.mention} successfully gave {member.mention} the role {role.mention}", allowed_mentions=discord.AllowedMentions.none())

        await log_moderation(guild=interaction.guild, action="Role Added", moderator=interaction.user, target=member, reason=f"Assigned {role.mention} to {member.mention}")

    #view information about a role
    @role_group.command(name="info", description="View information about a role")
    @app_commands.default_permissions(manage_roles=True)
    @app_commands.checks.has_permissions(manage_roles=True)
    async def role_view(self, interaction: discord.Interaction, role: discord.Role):

        embed = discord.Embed(title=f"Information about {role.name}", description=f"Here is the information on {role.name}", color=role.color if role.color.value else discord.Color.blurple())

        role_info = {
            "Role Name": role.mention,
            "Role ID": role.id,
            "Role Colour": str(role.color),
            "Role Position": role.position,
            "Role Created": format_timestamp(role.created_at),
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

    #remove role from user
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

    #create a role
    @role_group.command(name="create", description="Create a new server role")
    @app_commands.default_permissions(manage_roles=True)
    @app_commands.checks.has_permissions(manage_roles=True)
    async def role_create(self, interaction: discord.Interaction, name: str, colour: str = None, mentionable: bool = False, hoistable: bool = False):

        try:
            role = await interaction.guild.create_role(name=name, colour=discord.Colour.from_str(colour) if colour else discord.Colour.default(), mentionable=mentionable, hoist=hoistable)

        except discord.Forbidden:
            await interaction.response.send_message(no_permissions, ephemeral=True)
            return

        await interaction.response.send_message(f"{interaction.user.mention} successfully created {role.mention}", allowed_mentions=discord.AllowedMentions.none())

        await log_moderation(guild=interaction.guild, action="Role Created", moderator=interaction.user, target=None, reason=f"Created a new role: {role.mention}")

    #delete a role
    @role_group.command(name="delete", description="Delete a server role")
    @app_commands.default_permissions(manage_roles=True)
    @app_commands.checks.has_permissions(manage_roles=True)
    async def role_delete(self, interaction: discord.Interaction, role: discord.Role):

        role_name = role.name

        if interaction.user.id != interaction.guild.owner_id:
            if role >= interaction.user.top_role:
                await interaction.response.send_message("You cannot remove a role equal to or higher than your highest role.", ephemeral=True)
                return

        try:
            await role.delete()

        except discord.Forbidden:
            await interaction.response.send_message(no_permissions, ephemeral=True)
            return

        await interaction.response.send_message(f"{interaction.user.mention} successfully deleted the role `{role_name}`", allowed_mentions=discord.AllowedMentions.none())

        await log_moderation(guild=interaction.guild, action="Role Deleted", moderator=interaction.user, target=None, reason=f"Deleted a role: `{role_name}`")


async def setup(bot):
    await bot.add_cog(Role(bot))
