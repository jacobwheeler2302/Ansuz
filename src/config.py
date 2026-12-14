import sqlite3
from datetime import datetime, timezone

connection = sqlite3.connect("ansuz.db")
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

    connection.commit()


#default AutoMod settings
AUTOMOD_DEFAULTS = {
    "spam": {"enabled": 0, "threshold": 5, "interval_seconds": 5},
    "duplicates": {"enabled": 0, "threshold": 3, "interval_seconds": 10},
    "mentions": {"enabled": 0, "threshold": 5, "interval_seconds": 5},
    "links": {"enabled": 0, "threshold": 1, "interval_seconds": 0},
    "invites": {"enabled": 0, "threshold": 1, "interval_seconds": 0}
}


# Retrieve AutoMod settings
def get_automod_settings(guild_id: int):
    cursor.execute(
        """
        SELECT feature, enabled, threshold, interval_seconds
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

    for feature, enabled, threshold, interval in results:
        settings[feature] = {
            "enabled": enabled,
            "threshold": threshold,
            "interval_seconds": interval
        }

    return settings


#update AutoMod settings
def set_automod_setting(guild_id: int, feature: str, enabled: int = None, threshold: int = None, interval_seconds: int = None):
    if feature not in AUTOMOD_DEFAULTS:
        raise ValueError("Invalid AutoMod feature")

    current = get_automod_settings(guild_id)[feature]

    enabled = current["enabled"] if enabled is None else enabled
    threshold = current["threshold"] if threshold is None else threshold
    interval_seconds = (current["interval_seconds"] if interval_seconds is None else interval_seconds)

    cursor.execute(
        """
        INSERT INTO automod_config (
            guild_id, feature, enabled, threshold, interval_seconds
        )
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(guild_id, feature)
        DO UPDATE SET
            enabled = excluded.enabled,
            threshold = excluded.threshold,
            interval_seconds = excluded.interval_seconds
        """,
        (guild_id, feature, enabled, threshold, interval_seconds)
    )

    connection.commit()
