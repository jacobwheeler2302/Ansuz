# Ansuz

A Discord bot for server moderation and utilities, built with Python, `discord.py` and SQLite.

<a href="https://gitscore.live/repo-analyzer/jacobwheeler2302/Ansuz">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://gitscore.live/api/badge/repo/jacobwheeler2302/Ansuz?style=card&theme=dark" />
    <img src="https://gitscore.live/api/badge/repo/jacobwheeler2302/Ansuz?style=card" alt="GitScore Repo Score for jacobwheeler2302/Ansuz" />
  </picture>
</a>

## Commands

`<required>` `[optional]`

## Features

- Comprehensive server moderation
- Role management and administration
- Moderation logging
- Member and server information
- Interactive polls
- Persistent warning storage using SQLite
- Slash-command interface

### Moderation

| Command | Action | Permission |
| --- | --- | --- |
| `/kick <member> <reason>` | Kick a member | Kick Members |
| `/ban <member> <reason>` | Ban a member | Ban Members |
| `/unban <user_id> <reason>` | Unban a user | Ban Members |
| `/warn <member> <reason>` | Warn a member | Moderate Members |
| `/warnings <member>` | List a member's warnings | Moderate Members |
| `/unwarn <warning_id>` | Remove a warning | Moderate Members |
| `/timeout <member> <minutes> [reason]` | Time out a member (max 28 days) | Moderate Members |
| `/untimeout <member> [reason]` | Remove a timeout | Moderate Members |
| `/purge [member] [amount] [minutes]` | Bulk-delete messages | Manage Messages |
| `/lock [channel]` | Stop `@everyone` sending messages | Manage Channels |
| `/unlock [channel]` | Allow `@everyone` to send messages | Manage Channels |
| `/slowmode <seconds> [channel]` | Set slowmode (0 disables, max 6 hours) | Manage Channels |

> **Warning:** `/purge` with no options deletes every message it can in the current channel.

### Roles

| Command | Action | Permission |
| --- | --- | --- |
| `/role add <member> <role>` | Give a member a role | Manage Roles |
| `/role remove <member> <role>` | Remove a role from a member | Manage Roles |
| `/role create <name> [colour] [mentionable] [hoistable]` | Create a role (colour as hex, e.g. `#ff8800`) | Manage Roles |
| `/role delete <role>` | Delete a role | Manage Roles |
| `/role info <role>` | Show a role's details and permissions | Manage Roles |

### Utility

| Command | Action |
| --- | --- |
| `/help` | List commands |
| `/ping` | Show bot latency |
| `/poll <question> <minutes> <answer-1> <answer-2> [answer-3] [answer-4]` | Run a reaction poll and post the results |
| `/userinfo [member]` | Member details |
| `/serverinfo` | Server details |
| `/channelinfo [channel]` | Channel details |
| `/emojiinfo <emoji>` | Custom emoji details |
| `/viewpfp [member]` | Show a profile picture |
| `/botinfo` | Bot details |

Polls are not saved: restarting the bot cancels their results.

### Admin

| Command | Action | Who |
| --- | --- | --- |
| `/setup <channel>` | Set the moderation log channel | Administrator |
| `/reset` | Wipe all data for **every** server, after confirmation | Bot owner |

## Logging

Once `/setup` is run, moderation and role actions are posted to the log channel with the moderator, target, reason and time.

## Setup

Requires **Python 3.10+** and a [Discord application](https://discord.com/developers/applications) with a bot user.

1. In the Developer Portal, under **Bot**, enable the **Server Members** and **Message Content** intents.

2. Invite the bot with the `bot` and `applications.commands` scopes and these permissions: View Channels, Send Messages, Embed Links, Add Reactions, Read Message History, Manage Messages, Manage Channels, Manage Roles, Kick Members, Ban Members, Moderate Members.

3. Place the bot's role above any member or role it needs to manage.

4. Clone and install:

   ```bash
   git clone https://github.com/jacobwheeler2302/Ansuz.git
   cd Ansuz
   python3 -m venv .venv
   source .venv/bin/activate    # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

5. Create `.env` in the project root:

   ```env
   BOT_TOKEN=your_discord_bot_token
   ```

6. Set `OWNER_ID` in `src/commands/admin.py` to your Discord user ID. This controls who can run `/reset`.

7. Run from the project root:

   ```bash
   python -m src.main
   ```

## Project structure

```text
src/
├── commands/
│   ├── admin.py      # Setup and moderation commands
│   ├── general.py    # Utility commands and polls
│   └── role.py       # Role management commands
│
├── config.py         # SQLite storage and configuration
├── mod_logging.py    # Moderation log embeds
└── main.py           # Bot entry point
```

Data (log channel settings and warnings, keyed by server ID) is stored in `ansuz.db`.

## Contributing

Looking for someone with HTML skills to build a frontend.

If you found this helpful please consider buying me a coffee: [![Buy Me a Coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-support%20Ansuz-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/jacobwheeler2302)
## Author

[jacobwheeler2302](https://github.com/jacobwheeler2302)

## Licence

[MIT](LICENSE)


