import discord
from src.config import AUTOMOD_DEFAULTS, get_automod_settings, set_automod_setting

class MessageFilterSelect(discord.ui.Select):
    def __init__(self):
        options = []

        for feature, config in AUTOMOD_DEFAULTS.items():
            if feature in ("join_spam", "account_age", "nickname_changes", "username_changes"):
                continue

            name = feature.replace("_", " ").title()

            options.append(discord.SelectOption(label=name, value=feature, description=f"Configure the {name} filter"))

        super().__init__(placeholder="Select a message filter...", min_values=1, max_values=1, options=options)

    async def callback(self, interaction: discord.Interaction):
        feature = self.values[0]

        settings = get_automod_settings(interaction.guild.id)
        config = settings[feature]

        status = "Enabled" if config["enabled"] else "Disabled"

        embed = discord.Embed(title=feature.replace("_", " ").title(), description="Current message filter configuration", color=discord.Color.blurple())

        embed.add_field(name="Status", value=status, inline=True)
        embed.add_field(name="Action", value=config["action"].title(), inline=True)
        embed.add_field(name="Threshold", value=str(config["threshold"]), inline=True)
        embed.add_field(name="Interval", value=f"{config['interval_seconds']} seconds", inline=True)

        await interaction.response.edit_message(embed=embed, view=MessageFilterSettingsView(feature, interaction.guild.id))


class MessageFilterSettingsView(BaseMenuView):
    def __init__(self, feature: str, guild_id: int):
        super().__init__()
        self.feature = feature
        self.guild_id = guild_id

        settings = get_automod_settings(guild_id)
        enabled = settings[feature]["enabled"]

        button_label = "Disable Filter" if enabled else "Enable Filter"
        button_style = (discord.ButtonStyle.danger if enabled else discord.ButtonStyle.success)

        button = discord.ui.Button(label=button_label, style=button_style)

        button.callback = self.toggle_filter
        self.add_item(button)

    async def toggle_filter(self, interaction: discord.Interaction):
        settings = get_automod_settings(self.guild_id)
        current = settings[self.feature]["enabled"]

        set_automod_setting(self.guild_id, self.feature, enabled=0 if current else 1)

        updated = get_automod_settings(self.guild_id)
        config = updated[self.feature]

        status = "Enabled" if config["enabled"] else "Disabled"

        embed = discord.Embed(title=self.feature.replace("_", " ").title(), description="Current message filter configuration", color=discord.Color.blurple())

        embed.add_field(name="Status", value=status, inline=True)
        embed.add_field(name="Action", value=config["action"].title(), inline=True)
        embed.add_field(name="Threshold", value=str(config["threshold"]), inline=True)
        embed.add_field(name="Interval", value=f"{config['interval_seconds']} seconds", inline=True)

        await interaction.response.edit_message(embed=embed, view=MessageFilterSettingsView(self.feature, self.guild_id))

class MessageFilterSettingsView(BaseMenuView):
    def __init__(self, feature: str, guild_id: int):
        super().__init__()
        self.feature = feature
        self.guild_id = guild_id


class AutoModMainView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)

    @discord.ui.button(label="Message Filters", emoji="💬", style=discord.ButtonStyle.primary, row=0)
    async def message_filters(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(title="Message Filters", description="Configure Ansuz's message moderation filters.", color=discord.Color.blurple())
        await interaction.response.edit_message(embed=embed, view=MessageFiltersView())

    @discord.ui.button(label="Member Protection", emoji="🛡️", style=discord.ButtonStyle.primary, row=0)
    async def member_protection(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(title="Member Protection", description="Configure member protection filters.", color=discord.Color.blurple())
        await interaction.response.edit_message(embed=embed, view=MemberProtectionView())

    @discord.ui.button(label="Blocked Words", emoji="🚫", style=discord.ButtonStyle.secondary, row=1)
    async def blocked_words(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(title="Blocked Words", description="Manage your server's blocked words.", color=discord.Color.blurple())
        await interaction.response.edit_message(embed=embed, view=BlockedWordsView())

    @discord.ui.button(label="Exemptions", emoji="👥", style=discord.ButtonStyle.secondary, row=1)
    async def exemptions(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(title="Exemptions", description="Manage exempt users and roles.", color=discord.Color.blurple())
        await interaction.response.edit_message(embed=embed, view=ExemptionsView())

    @discord.ui.button(label="Moderation Logs", emoji="📋", style=discord.ButtonStyle.secondary, row=2)
    async def logs(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(title="Moderation Logs", description="View recent AutoMod actions.", color=discord.Color.blurple())
        await interaction.response.edit_message(embed=embed, view=LogsView())


class BaseMenuView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)

    @discord.ui.button(label="Back to Main Menu", emoji="⬅️", style=discord.ButtonStyle.secondary)
    async def back(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(title="Ansuz AutoModeration", description="Configure and manage your server's AutoModeration.", color=discord.Color.blurple())
        await interaction.response.edit_message(embed=embed, view=AutoModMainView())


class MessageFiltersView(BaseMenuView):
    def __init__(self):
        super().__init__()
        self.add_item(MessageFilterSelect())


class MemberProtectionView(BaseMenuView):
    pass


class BlockedWordsView(BaseMenuView):
    pass


class ExemptionsView(BaseMenuView):
    pass


class LogsView(BaseMenuView):
    pass
