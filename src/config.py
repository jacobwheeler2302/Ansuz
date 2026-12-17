import sqlite3
from datetime import datetime, timezone
import json

#BEFORE HOSTING IT AGAIN CHANGE THE NEXT LINE TO /data/ansuz.db
connection = sqlite3.connect("/data/ansuz.db")
cursor = connection.cursor()

#create table
cursor.execute("""
    CREATE TABLE IF NOT EXISTS guild_config (
        guild_id INTEGER PRIMARY KEY,
        log_channel_id INTEGER
    )
""")

#create warn table
cursor.execute("""
    CREATE TABLE IF NOT EXISTS warnings (
        warning_id INTEGER PRIMARY KEY AUTOINCREMENT,
        guild_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        moderator_id INTEGER NOT NULL,
        reason TEXT NOT NULL,
        timestamp TEXT NOT NULL
    )
""")

#create automod table
cursor.execute("""
    CREATE TABLE IF NOT EXISTS automod_config (
        guild_id INTEGER NOT NULL,
        feature TEXT NOT NULL,
        enabled INTEGER NOT NULL DEFAULT 0,
        threshold INTEGER NOT NULL DEFAULT 5,
        interval_seconds INTEGER NOT NULL DEFAULT 5,
        PRIMARY KEY (guild_id, feature)
    )
""")

connection.commit()

#tells the bot where to log
def set_log_channel(guild_id: int, channel_id: int):
    cursor.execute(
        """
        INSERT INTO guild_config (guild_id, log_channel_id)
        VALUES (?, ?)
        ON CONFLICT(guild_id)
        DO UPDATE SET log_channel_id = excluded.log_channel_id
        """,
        (guild_id, channel_id)
    )

    connection.commit()


#select the correct channel
def get_log_channel(guild_id: int):
    cursor.execute(
        "SELECT log_channel_id FROM guild_config WHERE guild_id = ?",
        (guild_id,)
    )

    result = cursor.fetchone()

    return result[0] if result else None


#add a warning and log it
def add_warning(guild_id: int, user_id: int, moderator_id: int, reason: str):
    timestamp = datetime.now(timezone.utc).isoformat()

    cursor.execute(
        """
        INSERT INTO warnings (guild_id, user_id, moderator_id, reason, timestamp)
        VALUES (?, ?, ?, ?, ?)
        """,
        (guild_id, user_id, moderator_id, reason, timestamp)
    )

    connection.commit()

    return cursor.lastrowid


#retrieve the warnings to view
def get_warnings(guild_id: int, user_id: int):
    cursor.execute(
        """
        SELECT warning_id, moderator_id, reason, timestamp
        FROM warnings
        WHERE guild_id = ? AND user_id = ?
        ORDER BY warning_id DESC
        """,
        (guild_id, user_id)
    )

    return cursor.fetchall()


#remove specified warning
def remove_warning(guild_id: int, warning_id: int):
    cursor.execute(
        """
        DELETE FROM warnings
        WHERE guild_id = ? AND warning_id = ?
        RETURNING user_id, reason
        """,
        (guild_id, warning_id)
    )

    result = cursor.fetchone()
    connection.commit()

    return result if result else None


#reset the database
def reset_database():
    cursor.execute("DELETE FROM guild_config")
    cursor.execute("DELETE FROM warnings")
    cursor.execute("DELETE FROM automod_config")
    cursor.execute("DELETE FROM automod_exemptions")
    cursor.execute("DELETE FROM automod_blocked_words")
    cursor.execute("DELETE FROM automod_logs")

    connection.commit()


AUTOMOD_DEFAULTS = {
    #message protection
    "spam": {
        "enabled": 0,
        "threshold": 5,
        "interval_seconds": 5,
        "action": "delete",
        "settings": {}
    },
    "duplicates": {
        "enabled": 0,
        "threshold": 3,
        "interval_seconds": 10,
        "action": "delete",
        "settings": {}
    },
    "mentions": {
        "enabled": 0,
        "threshold": 5,
        "interval_seconds": 0,
        "action": "delete",
        "settings": {}
    },
    "links": {
        "enabled": 0,
        "threshold": 1,
        "interval_seconds": 0,
        "action": "delete",
        "settings": {}
    },
    "invites": {
        "enabled": 0,
        "threshold": 1,
        "interval_seconds": 0,
        "action": "delete",
        "settings": {}
    },
    "emojis": {
        "enabled": 0,
        "threshold": 5,
        "interval_seconds": 0,
        "action": "delete",
        "settings": {}
    },
    "caps": {
        "enabled": 0,
        "threshold": 70,
        "interval_seconds": 0,
        "action": "delete",
        "settings": {}
    },
    "characters": {
        "enabled": 0,
        "threshold": 2000,
        "interval_seconds": 0,
        "action": "delete",
        "settings": {}
    },
    "attachments": {
        "enabled": 0,
        "threshold": 5,
        "interval_seconds": 0,
        "action": "delete",
        "settings": {}
    },
    "blocked_words": {
        "enabled": 0,
        "threshold": 1,
        "interval_seconds": 0,
        "action": "delete",
        "settings": {}
    },
    "embeds": {
        "enabled": 0,
        "threshold": 1,
        "interval_seconds": 0,
        "action": "delete",
        "settings": {}
    },

    #member protection
    "join_spam": {
        "name": "Join Spam",
        "enabled": 0,
        "threshold": 5,
        "interval_seconds": 10,
        "action": "log",
        "settings": {}
    },
    "account_age": {
        "name": "Account Age",
        "enabled": 0,
        "threshold": 7,
        "interval_seconds": 0,
        "action": "log",
        "settings": {}
    },
    "nickname_changes": {
        "name": "Nickname Changes",
        "enabled": 0,
        "threshold": 3,
        "interval_seconds": 60,
        "action": "log",
        "settings": {}
    },
    "username_changes": {
        "name": "Username Changes",
        "enabled": 0,
        "threshold": 3,
        "interval_seconds": 60,
        "action": "log",
        "settings": {}
    }
}


#retrieve AutoMod settings
def get_automod_settings(guild_id: int):
    cursor.execute(
        """
        SELECT feature, enabled, threshold, interval_seconds,
               action, settings_json
        FROM automod_config
        WHERE guild_id = ?
        """,
        (guild_id,)
    )

    results = cursor.fetchall()

    settings = {
        feature: values.copy()
        for feature, values in AUTOMOD_DEFAULTS.items()
    }

    for feature, enabled, threshold, interval, action, settings_json in results:
        settings[feature].update({
            "enabled": enabled,
            "threshold": threshold,
            "interval_seconds": interval,
            "action": action,
            "settings": json.loads(settings_json)
        })

    return settings


#update automod settings
def set_automod_setting(
    guild_id: int,
    feature: str,
    enabled: int = None,
    threshold: int = None,
    interval_seconds: int = None,
    action: str = None,
    settings: dict = None
):
    if feature not in AUTOMOD_DEFAULTS:
        raise ValueError("Invalid AutoMod feature")

    current = get_automod_settings(guild_id)[feature]

    enabled = current["enabled"] if enabled is None else enabled
    threshold = current["threshold"] if threshold is None else threshold
    interval_seconds = (
        current["interval_seconds"]
        if interval_seconds is None else interval_seconds
    )
    action = current["action"] if action is None else action
    settings = current["settings"] if settings is None else settings

    if enabled not in (0, 1):
        raise ValueError("Enabled must be 0 or 1")

    if action not in ("delete", "warn", "timeout", "log"):
        raise ValueError("Invalid AutoMod action")

    if not isinstance(threshold, int) or threshold < 1:
        raise ValueError("Threshold must be a positive integer")

    if not isinstance(interval_seconds, int) or interval_seconds < 0:
        raise ValueError("Interval must be a non-negative integer")

    if not isinstance(settings, dict):
        raise ValueError("Settings must be a dictionary")

    cursor.execute(
        """
        INSERT INTO automod_config (
            guild_id, feature, enabled, threshold,
            interval_seconds, action, settings_json
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(guild_id, feature)
        DO UPDATE SET
            enabled = excluded.enabled,
            threshold = excluded.threshold,
            interval_seconds = excluded.interval_seconds,
            action = excluded.action,
            settings_json = excluded.settings_json
        """,
        (
            guild_id,
            feature,
            enabled,
            threshold,
            interval_seconds,
            action,
            json.dumps(settings)
        )
    )

    connection.commit()


#automod exemptions
cursor.execute("""
    CREATE TABLE IF NOT EXISTS automod_exemptions (
        guild_id INTEGER NOT NULL,
        target_id INTEGER NOT NULL,
        target_type TEXT NOT NULL
            CHECK (target_type IN ('user', 'role')),
        PRIMARY KEY (guild_id, target_id, target_type)
    )
""")

#custom blocked words
cursor.execute("""
    CREATE TABLE IF NOT EXISTS automod_blocked_words (
        word_id INTEGER PRIMARY KEY AUTOINCREMENT,
        guild_id INTEGER NOT NULL,
        word TEXT NOT NULL COLLATE NOCASE,
        match_type TEXT NOT NULL DEFAULT 'contains'
            CHECK (match_type IN ('contains', 'exact')),
        UNIQUE (guild_id, word)
    )
""")

#automod action logs
cursor.execute("""
    CREATE TABLE IF NOT EXISTS automod_logs (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        guild_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        feature TEXT NOT NULL,
        action TEXT NOT NULL,
        reason TEXT,
        timestamp TEXT NOT NULL
    )
""")

#indexes for faster database lookups
cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_automod_exemptions_guild
    ON automod_exemptions (guild_id)
""")

cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_automod_words_guild
    ON automod_blocked_words (guild_id)
""")

cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_automod_logs_guild
    ON automod_logs (guild_id, timestamp)
""")

#warning lookup index
cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_warnings_guild_user
    ON warnings (guild_id, user_id)
""")

#autoMod feature lookup index
cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_automod_config_guild
    ON automod_config (guild_id)
""")

#add new columns to existing AutoMod configuration table
cursor.execute("PRAGMA table_info(automod_config)")
existing_columns = [column[1] for column in cursor.fetchall()]

if "action" not in existing_columns:
    cursor.execute("""
        ALTER TABLE automod_config
        ADD COLUMN action TEXT NOT NULL DEFAULT 'delete'
    """)

if "settings_json" not in existing_columns:
    cursor.execute("""
        ALTER TABLE automod_config
        ADD COLUMN settings_json TEXT NOT NULL DEFAULT '{}'
    """)

connection.commit()


#add an AutoMod exemption
def add_automod_exemption(
    guild_id: int,
    target_id: int,
    target_type: str
):
    if target_type not in ("user", "role"):
        raise ValueError("Target type must be user or role")

    cursor.execute(
        """
        INSERT OR IGNORE INTO automod_exemptions
        (guild_id, target_id, target_type)
        VALUES (?, ?, ?)
        """,
        (guild_id, target_id, target_type)
    )

    connection.commit()


#remove an AutoMod exemption
def remove_automod_exemption(
    guild_id: int,
    target_id: int,
    target_type: str
):
    cursor.execute(
        """
        DELETE FROM automod_exemptions
        WHERE guild_id = ? AND target_id = ? AND target_type = ?
        """,
        (guild_id, target_id, target_type)
    )

    connection.commit()


#retrieve all exemptions
def get_automod_exemptions(guild_id: int):
    cursor.execute(
        """
        SELECT target_id, target_type
        FROM automod_exemptions
        WHERE guild_id = ?
        ORDER BY target_type, target_id
        """,
        (guild_id,)
    )

    return cursor.fetchall()


#check whether a user or one of their roles is exempt
def is_automod_exempt(guild_id: int, user_id: int, role_ids: list):
    cursor.execute(
        """
        SELECT 1 FROM automod_exemptions
        WHERE guild_id = ?
        AND (
            (target_id = ? AND target_type = 'user')
            OR (target_id IN ({}) AND target_type = 'role')
        )
        LIMIT 1
        """.format(",".join("?" for _ in role_ids) or "NULL"),
        (guild_id, user_id, *role_ids)
    )

    return cursor.fetchone() is not None


#add a blocked word
def add_blocked_word(
    guild_id: int,
    word: str,
    match_type: str = "contains"
):
    if match_type not in ("contains", "exact"):
        raise ValueError("Invalid match type")

    word = word.strip()

    if not word:
        raise ValueError("Word cannot be empty")

    cursor.execute(
        """
        INSERT OR IGNORE INTO automod_blocked_words
        (guild_id, word, match_type)
        VALUES (?, ?, ?)
        """,
        (guild_id, word, match_type)
    )

    connection.commit()


#remove a blocked word
def remove_blocked_word(guild_id: int, word_id: int):
    cursor.execute(
        """
        DELETE FROM automod_blocked_words
        WHERE guild_id = ? AND word_id = ?
        """,
        (guild_id, word_id)
    )

    connection.commit()


#retrieve blocked words
def get_blocked_words(guild_id: int):
    cursor.execute(
        """
        SELECT word_id, word, match_type
        FROM automod_blocked_words
        WHERE guild_id = ?
        ORDER BY word COLLATE NOCASE
        """,
        (guild_id,)
    )

    return cursor.fetchall()


#record an AutoMod action
def add_automod_log(
    guild_id: int,
    user_id: int,
    feature: str,
    action: str,
    reason: str = None
):
    timestamp = datetime.now(timezone.utc).isoformat()

    cursor.execute(
        """
        INSERT INTO automod_logs (
            guild_id, user_id, feature, action, reason, timestamp
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (guild_id, user_id, feature, action, reason, timestamp)
    )

    connection.commit()


#retrieve recent AutoMod logs
def get_automod_logs(guild_id: int, limit: int = 25):
    cursor.execute(
        """
        SELECT user_id, feature, action, reason, timestamp
        FROM automod_logs
        WHERE guild_id = ?
        ORDER BY log_id DESC
        LIMIT ?
        """,
        (guild_id, limit)
    )

    return cursor.fetchall()
