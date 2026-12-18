# Ansuz

A Discord bot for server moderation and utilities, built with Python, `discord.py` and SQLite. STILL IN DEVELOPMENT. 

<a href="https://gitscore.live/repo-analyzer/jacobwheeler2302/Ansuz">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://gitscore.live/api/badge/repo/jacobwheeler2302/Ansuz?style=card&theme=dark" />
    <img src="https://gitscore.live/api/badge/repo/jacobwheeler2302/Ansuz?style=card" alt="GitScore Repo Score for jacobwheeler2302/Ansuz" />
  </picture>
</a>

## Features

- Server moderation and administration
- Role management
- Moderation logging
- Member, server and channel information
- Interactive polls
- Persistent warning storage
- SQLite database integration
- AutoMod configuration
- Native Discord slash commands

## Commands

`<required>` `[optional]`

### Moderation

| Command | Description | Permission |
| --- | --- | --- |
| `/kick <member> <reason>` | Kick a member | Kick Members |
| `/ban <member> <reason>` | Ban a member | Ban Members |
| `/unban <user_id> <reason>` | Unban a user | Ban Members |
| `/warn <member> <reason>` | Warn a member | Moderate Members |
| `/warnings <member>` | List a member's warnings | Moderate Members |
| `/unwarn <warning_id>` | Remove a warning | Moderate Members |
| `/timeout <member> <minutes> [reason]` | Timeout a member (max 28 days) | Moderate Members |
| `/untimeout <member> [reason]` | Remove a timeout | Moderate Members |
| `/purge [member] [amount] [minutes]` | Bulk-delete messages | Manage Messages |
| `/lock [channel]` | Lock a channel | Manage Channels |
| `/unlock [channel]` | Unlock a channel | Manage Channels |
| `/slowmode <seconds> [channel]` | Configure channel slowmode | Manage Channels |

> **Warning:** `/purge` without options deletes every message it can in the current channel.

### Roles

| Command | Description | Permission |
| --- | --- | --- |
| `/role add <member> <role>` | Give a member a role | Manage Roles |
| `/role remove <member> <role>` | Remove a role from a member | Manage Roles |
| `/role create <name> [colour] [mentionable] [hoistable]` | Create a role | Manage Roles |
| `/role delete <role>` | Delete a role | Manage Roles |
| `/role info <role>` | View role information and permissions | Manage Roles |

Colours can be supplied as hexadecimal values (e.g. `#ff8800`).

### Utilities

| Command | Description |
| --- | --- |
| `/help` | Display available commands |
| `/ping` | Show bot latency |
| `/poll <question> <minutes> <answer-1> <answer-2> [answer-3] [answer-4]` | Create a reaction-based poll |
| `/userinfo [member]` | View member information |
| `/serverinfo` | View server information |
| `/channelinfo [channel]` | View channel information |
| `/emojiinfo <emoji>` | View custom emoji information |
| `/viewpfp [member]` | View a member's profile picture |
| `/botinfo` | View bot information |

**Note:** Polls are not persistent. Restarting the bot cancels active polls.

### Administration

| Command | Description | Permission |
| --- | --- | --- |
| `/setup <channel>` | Configure the moderation log channel | Administrator |
| `/reset` | Reset stored data across all servers, after confirmation | Bot owner |

### AutoMod

| Command | Description | Permission |
| --- | --- | --- |
| `/automod status` | View AutoMod configuration and status | Manage Server |

**Note:** AutoMod is under development. Configuration and status functionality is available, but automatic enforcement is not yet fully implemented.

## Moderation Logging

Ansuz supports configurable moderation logging.

Run `/setup` to select a channel for moderation logs.

Supported logging includes:
- Member moderation actions.
- Warning management.
- Role creation, deletion and management.
- Channel locking and unlocking.
- Message purges.

Logs include relevant information such as the moderator, target, reason and timestamp.

## Installation

### Requirements

- Python 3.10+
- A Discord application with a bot user
- `discord.py`
- `python-dotenv`

### 1. Clone the repository

```bash
git clone https://github.com/jacobwheeler2302/Ansuz.git
cd Ansuz
```

### 2. Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows:

```powershell
.venv\Scripts\activate
```

Install the requirements:

```bash
pip install -r requirements.txt
```

### 3. Configure your bot

Create a `.env` file in the project root:

```env
BOT_TOKEN=your_discord_bot_token
```

In the [Discord Developer Portal](https://discord.com/developers/applications), enable:

- Server Members Intent
- Message Content Intent

### 4. Configure the bot owner

Set `OWNER_ID` in `src/commands/admin.py` to your Discord user ID.

This determines who can use the `/reset` command.

### 5. Start the bot

From the project root:

```bash
python -m src.main
```

## Hosting and Database

Ansuz uses SQLite for persistent data storage.

The database is stored at:

```text
/data/db
```

The bot is currently hosted on **FadeHost**, using its persistent `/data` storage.

When hosting Ansuz elsewhere, ensure the database path exists and is writable. Persistent storage is important to prevent database records from being lost during restarts or redeployments.

Stored information includes:
- Server configuration.
- Moderation log channel settings.
- Member warnings.
- AutoMod configuration and related settings.

## Project Structure

```text
Ansuz/
├── src/
│   ├── commands/
│   │   ├── admin.py
│   │   ├── automod.py
│   │   ├── general.py
│   │   └── role.py
│   ├── config.py
│   ├── mod_logging.py
│   └── main.py
├── .gitignore
├── LICENSE
├── requirements.txt
└── README.md
```

## Want to Contribute?

Ansuz is an ongoing project, and contributions are always welcome!

I'm particularly interested in finding someone with experience in **HTML and CSS** who would be interested in helping develop a web-based front end for Ansuz.

Other contributions, suggestions and bug reports are welcome too. Feel free to open an issue or submit a pull request.

## Support Ansuz

If you enjoy using Ansuz or want to support its development, consider buying me a coffee!

[![Buy Me a Coffee](https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png)](https://buymeacoffee.com/jacobwheeler2302)

## Author

[jacobwheeler2302](https://github.com/jacobwheeler2302)

## Licence

[MIT](LICENSE)
