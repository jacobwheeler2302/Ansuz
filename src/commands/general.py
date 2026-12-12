import discord
from discord import app_commands
from discord.ext import commands
import asyncio


class General(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    #check bot latency in ms
    @app_commands.command(name="ping", description="Check if the bot is online")
    async def ping(self, interaction: discord.Interaction):
        latency = round(self.bot.latency * 1000)
        await interaction.response.send_message(f"Latency is: {latency} ms")

    #show all commands
    @app_commands.command(name="help", description="Show all available commands")
    async def help_command(self, interaction: discord.Interaction):
        commands_list = sorted(
        [
            command for command in self.bot.tree.get_commands()
            if (
                command.default_permissions is None
                or interaction.user.id == interaction.guild.owner_id
                or interaction.user.guild_permissions.administrator
                or interaction.user.guild_permissions.is_superset(command.default_permissions)
            )   
        ],
        key=lambda command: command.name
)

        embed = discord.Embed(title="Ansuz Commands", description="Here are all available commands:", color=discord.Color.blurple())

        for command in commands_list:
            embed.add_field(name=f"/{command.name}", value=command.description, inline=False)

        await interaction.response.send_message(embed=embed)

    #show info for specified user
    @app_commands.command(name="userinfo", description="Info about the specified user")
    async def userinfo(self, interaction: discord.Interaction, member: discord.Member = None):
        if member is None:
            member = interaction.user

        embed = discord.Embed(title=f"Information about {member.display_name}", description=f"Here is the information on {member.mention}", color=discord.Color.blurple())

        user_info = {
            "username": member.name,
            "displayname": member.display_name,
            "accountcreated": member.created_at.strftime("%d-%m-%Y %H:%M:%S UTC"),
            "serverjoined": member.joined_at.strftime("%d-%m-%Y %H:%M:%S UTC"),
            "userid": member.id
        }

        embed.add_field(name="Username", value=user_info["username"], inline=True)
        embed.add_field(name="Display name", value=user_info["displayname"], inline=True)
        embed.add_field(name="Account Created", value=user_info["accountcreated"], inline=True)
        embed.add_field(name="Date Joined", value=user_info["serverjoined"], inline=True)
        embed.add_field(name="User ID", value=user_info["userid"], inline=True)

        await interaction.response.send_message(content=member.mention, embed=embed)

    #show info for the current server
    @app_commands.command(name="serverinfo", description="Info about current server")
    async def serverinfo(self, interaction: discord.Interaction):
        guild = interaction.guild
        embed = discord.Embed(title=f"Information about {guild.name}", description=f"Here is the information on {guild.name}", color=discord.Color.blurple())

        server_info = {
            "servername": guild.name,
            "serverowner": guild.owner, 
            "membercount": guild.member_count,
            "creationdate": guild.created_at.strftime("%d-%m-%Y %H:%M:%S UTC")
        }
        
        embed.add_field(name="Server Name", value=server_info["servername"], inline=True)
        embed.add_field(name="Server Owner", value=server_info["serverowner"], inline=True)
        embed.add_field(name="Member Count", value=server_info["membercount"], inline=True)
        embed.add_field(name="Server Creation Date", value=server_info["creationdate"], inline=True)

        await interaction.response.send_message(embed=embed)

    #show specified users pfp
    @app_commands.command(name="viewpfp", description="View a specified user's profile picture")
    async def viewpfp(self, interaction : discord.Interaction, member : discord.Member = None):
        if member is None:
            member = interaction.user
        
        user_info = {"pfp": member.display_avatar.url, "displayname": member.display_name}

        embed = discord.Embed(title=f"{member.display_name}", color=discord.Color.blurple())
        embed.set_image(url=user_info["pfp"])

        await interaction.response.send_message(embed=embed)

    #show bot info
    @app_commands.command(name="botinfo", description="View the info on this bot")
    async def botinfo(self, interaction : discord.Interaction):
        bot_info = {"username": self.bot.user.name, "creationdate": self.bot.user.created_at.strftime("%d-%m-%Y %H:%M:%S UTC")}
        
        embed = discord.Embed(title=f"Info about {self.bot.user.name}", description=f"Here is the info for {self.bot.user.name}, aka this bot", color=discord.Color.blurple())

        embed.add_field(name="Name", value=bot_info["username"], inline=True)
        embed.add_field(name="Creation Date", value=bot_info["creationdate"], inline=True)

        await interaction.response.send_message(embed=embed)

    #show info for specified role
    @app_commands.command(name="roleinfo", description="Info about the specified role")
    async def roleinfo(self, interaction : discord.Interaction, role : discord.Role):
        role_info = {
            "rolename": role.name, 
            "rolecolour": str(role.colour), 
            "roleID": role.id,
            "mentionable": role.mentionable,
            "usernumbers": len(role.members)
            }
        embed = discord.Embed(title=f"Info about {role.name}", description=f"Here is the info for {role.name}", color=discord.Color.blurple())

        embed.add_field(name="Name", value=role_info["rolename"], inline=True)
        embed.add_field(name="Colour", value=role_info["rolecolour"], inline=True)
        embed.add_field(name="Role ID", value=role_info["roleID"], inline=True)
        embed.add_field(name="Mentionable?", value=role_info["mentionable"], inline=True)
        embed.add_field(name="No. of Users", value=role_info["usernumbers"], inline=True)

        await interaction.response.send_message(embed=embed)

    #shows info for the specified channel
    @app_commands.command(name="channelinfo", description="Shows information for the specified channel")
    async def channelinfo(self, interaction : discord.Interaction, channel: discord.abc.GuildChannel = None):
        
        if channel is None:
            channel = interaction.channel
        
        channel_info = {"channelname": channel.name, "channeltype": channel.type}

        embed = discord.Embed(title=f"Info about {channel.name}", description=f"Here is the info for {channel.name}")

        embed.add_field(name="Name", value=channel_info["channelname"], inline=True)
        embed.add_field(name="Type", value=channel_info["channeltype"], inline=True)

        if channel.type == discord.ChannelType.text:
            channel_info["slowmode"] = channel.slowmode_delay
            embed.add_field(name="Slowmode", value=channel_info["slowmode"], inline=True)

        if channel.type == discord.ChannelType.voice:
            channel_info["userlimit"] = channel.user_limit
            if channel.user_limit == 0:
                channel_info["userlimit"] = "Unlimited"
            embed.add_field(name="User Limit", value=channel_info["userlimit"], inline=True)

        await interaction.response.send_message(embed=embed)

    #shows info for specified emoji
    @app_commands.command(name="emojiinfo", description="Shows information for the specified emoji")
    async def emojiinfo(self, interaction: discord.Interaction, emoji: str):

        partial_emoji = discord.PartialEmoji.from_str(emoji)

        if partial_emoji.id is None:
            await interaction.response.send_message("Please provide a custom server emoji.", ephemeral=True)
            return

        emoji_obj = interaction.guild.get_emoji(partial_emoji.id)

        if emoji_obj is None:
            await interaction.response.send_message("Couldn't find that emoji in this server.", ephemeral=True)
            return

        emoji_info = {
            "emojiname": emoji_obj.name,
            "emojiID": emoji_obj.id,
            "emojiurl": emoji_obj.url,
            "emojicreator": emoji_obj.user.name if emoji_obj.user else "Unknown"
        }

        embed = discord.Embed(title=f"Info about {emoji_obj.name}", color=discord.Color.blurple())

        embed.add_field(name="Name", value=emoji_info["emojiname"], inline=True)
        embed.add_field(name="ID", value=emoji_info["emojiID"], inline=True)
        embed.add_field(name="URL", value=emoji_info["emojiurl"], inline=True)
        embed.add_field(name="Creator", value=emoji_info["emojicreator"], inline=True)
        embed.set_image(url=emoji_obj.url)

        await interaction.response.send_message(embed=embed)

    # creates a poll
    @app_commands.rename(option1="answer-1", option2="answer-2", option3="answer-3", option4="answer-4")
    @app_commands.command(name="poll", description="Create a poll")
    async def poll(self, interaction: discord.Interaction, question: str, minutes: int, option1: str, option2: str, option3: str = None, option4: str = None):
        reactions = [
            "\U00000031\U0000FE0F\U000020E3",
            "\U00000032\U0000FE0F\U000020E3",
            "\U00000033\U0000FE0F\U000020E3",
            "\U00000034\U0000FE0F\U000020E3"
        ]

        options = [option1, option2, option3, option4]
        options = [option for option in options if option is not None]

        if minutes < 1:
            await interaction.response.send_message("Minutes needs to be 1 or greater. Try again.", ephemeral=True)
            return

        poll_options = reactions[:len(options)]

        poll_text = f"{question}\n\nReact:\n" + "\n".join(f"{reaction} for {option}" for reaction, option in zip(poll_options, options))

        await interaction.response.send_message(poll_text)
        message = await interaction.original_response()

        for reaction in poll_options:
            await message.add_reaction(reaction)

        await asyncio.sleep(minutes * 60)

        message = await message.channel.fetch_message(message.id)

        reactionnumbers = {str(reaction.emoji): reaction.count - 1 for reaction in message.reactions}

        results = [(option, reactionnumbers.get(reaction, 0)) for option, reaction in zip(options, poll_options)]

        ranked_reactions = sorted(results, key=lambda result: result[1], reverse=True)

        if not ranked_reactions:
            await message.channel.send("No results were recorded.")
            return

        highest_votes = ranked_reactions[0][1]
        winners = [option for option, votes in ranked_reactions if votes == highest_votes]

        if len(winners) > 1:
            result_text = f"It's a tie! {', '.join(winners)}"
        else:
            result_text = f"Winner: {winners[0]}"

        result_text += "\n\n**Final results:**\n"
        result_text += "\n".join(f"{i}. {option} — {votes} votes" for i, (option, votes) in enumerate(ranked_reactions, start=1))

        await message.channel.send(result_text)


async def setup(bot):
    await bot.add_cog(General(bot))
