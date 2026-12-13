# Ansuz

A multi-purpose Discord bot built with Python and `discord.py`, focused on server moderation, administration and management.

<a href="https://gitscore.live/repo-analyzer/jacobwheeler2302/Ansuz">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://gitscore.live/api/badge/repo/jacobwheeler2302/Ansuz?style=card&theme=dark" />
    <img src="https://gitscore.live/api/badge/repo/jacobwheeler2302/Ansuz?style=card" alt="GitScore Repo Score for jacobwheeler2302/Ansuz" />
  </picture>
</a>

## Features

### Moderation
- `/kick` — Kick a member.
- `/ban` — Ban a member.
- `/unban` — Unban a user.
- `/warn` — Issue a warning.
- `/warnings` — View a member's warnings.
- `/unwarn` — Remove a warning.
- `/timeout` — Temporarily timeout a member.
- `/untimeout` — Remove a member's timeout.
- `/purge` — Bulk-delete messages.
- `/lock` — Lock a channel.

### Administration
- `/setup` — Configure the server's moderation log channel.
- `/reset` — Reset Ansuz's database (bot owner only).
- `/help` — View available commands.

### Logging
- Automatic moderation logs.
- Records moderators, affected users, reasons and timestamps.
- Configurable logging channel for each server.

## Technology

- **Python** — Main programming language.
- **discord.py** — Discord API integration.
- **SQLite** — Persistent data storage.
- **python-dotenv** — Environment variable management.

## Project Structure

```text
Ansuz/
├── src/
│   ├── commands/
│   │   ├── admin.py
│   │   └── general.py
│   ├── config.py
│   ├── mod_logging.py
│   └── main.py
├── .env
├── .gitignore
├── Ansuz.db
├── requirements.txt
└── README.md
```

## Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/jacobwheeler2302/Ansuz.git
   cd Ansuz
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root:

   ```env
   BOT_TOKEN=your_discord_bot_token
   ```

5. Start the bot:

   ```bash
   python -m src.main
   ```

## Database

Ansuz uses SQLite to store persistent server data, including:

- Server configuration.
- Moderation log channel settings.
- Member warnings.

Each server's data is associated with its Discord server ID.

## Development

Ansuz is an actively developed project. New features, improvements and additional server management tools are planned.

## Author

Developed by [medapro1919](https://github.com/medapro1919).

## License

Ansuz is open-source software licensed under the [MIT License](LICENSE).

Currently looking for someone with HTML skills to do frontend. 
