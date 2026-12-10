"""I Manage Storage (Manager)"""

import os
import pathlib
import sqlite3  # i love SQL <3
import time
from typing import Any, ClassVar

from . import exceptions, globals, logger

# TODO: i should maybe split up the folder management part from the db part but ehhhhh

# classic storage part

storage_path = os.getenv("XDG_DATA_HOME", None)
# storage path setup
if storage_path is None:
    storage_path = os.getenv("HOME", None)
    if storage_path is None:
        msg = "No way to get data home (neither XDG_DATA_HOME nor HOME is set)"
        raise OSError(msg)
    else:
        storage_path += "/.local/share"
storage_path += "/fembot"

if not pathlib.Path(storage_path).exists():
    pathlib.Path(storage_path).mkdir(mode=0o755)
# # #


class Corpus:
    """Stores data about a corpus."""

    chain: str
    last_update: int
    user_id: int
    channel_id: int

    def __init__(
        self, chain: str, user_id: int, channel_id: int, last_update: int = -1
    ) -> None:
        """Create a Corpus."""
        self.chain = chain
        self.user_id = user_id
        self.channel_id = channel_id
        self.last_update = last_update if last_update != -1 else int(time.time())

class StorageManager:
    db: ClassVar[sqlite3.Connection]
    cursor: ClassVar[sqlite3.Cursor]
    initialized: ClassVar[bool] = False


def get_storage_path(guild_id: int) -> str:
    """Get the absolute path where the guild's data is stored.

    Returns:
        The absolute path towards the guild's data.

    Raises:
        OSError: The storage path could not be determined.

    """
    if storage_path is None:
        msg = "Storage could not be set up."
        raise OSError(msg)
    return storage_path + "/" + str(guild_id)


def get_playback_storage_path(guild_id: int) -> str:
    return get_storage_path(guild_id) + "/playback"


def clear_playback_folder(guild_id: int) -> None:
    if storage_path is None:
        msg_0 = "Storage could not be set up."
        raise OSError(msg_0)
    for j in pathlib.Path(storage_path + "/" + str(guild_id) + "/playback").iterdir():
        j.unlink()
        logger.log(f"Removed temp playback file {j.name} for guild `{guild_id}`")


# mixed part


def init() -> None:
    """Initialize the bot's storage.

    Raises:
        OSError: The storage could not be set up.

    """
    if storage_path is None:
        msg_0 = "Storage could not be set up."
        raise OSError(msg_0)

    for i in globals.client.guilds:
        if not pathlib.Path(storage_path + "/" + str(i.id)).exists():
            pathlib.Path(storage_path + "/" + str(i.id)).mkdir(mode=0o755)
            logger.log(f"Added storage folder for guild {i.name} (`{i.id}`)")
        if not pathlib.Path(storage_path + "/" + str(i.id) + "/playback").exists():
            pathlib.Path(storage_path + "/" + str(i.id) + "/playback").mkdir(mode=0o755)
            logger.log(f"Added playback storage folder for guild {i.name} (`{i.id}`)")
        clear_playback_folder(i.id)

    StorageManager.db = sqlite3.connect(storage_path + "/" + "storage.db")
    StorageManager.cursor = StorageManager.db.cursor()
    StorageManager.cursor.row_factory = sqlite3.Row
    StorageManager.cursor.execute("""
        CREATE TABLE IF NOT EXISTS guilds (
uid INTEGER PRIMARY KEY AUTOINCREMENT,
guild_id INTEGER NOT NULL,
new_channel_category_id INTEGER,
personal_channels_enabled INTEGER,
no_ping_replies_enabled INTEGER,
unprompted_no_ping_replies_enabled INTEGER,
enable_the_kirk INT
);
""")
    StorageManager.cursor.execute("""
            CREATE TABLE IF NOT EXISTS corpuses (
    user_id INTEGER NOT NULL,
    channel_id INTEGER NOT NULL,
    corpus VARCHAR(255),
    last_update INTEGER,
    PRIMARY KEY (user_id, channel_id)
    );
    """)
    StorageManager.cursor.execute("""
        CREATE TABLE IF NOT EXISTS kirky_messages (
uid INTEGER PRIMARY KEY AUTOINCREMENT,
guild_id INTEGER NOT NULL,
message VARCHAR(255) NOT NULL
);
""")
    StorageManager.cursor.execute("""
        CREATE TABLE IF NOT EXISTS aliases (
uid INTEGER PRIMARY KEY AUTOINCREMENT,
guild_id INTEGER NOT NULL,
name VARCHAR(255) NOT NULL,
content VARCHAR(255) NOT NULL
);
""")
    StorageManager.cursor.execute("""
        CREATE TABLE IF NOT EXISTS trusted_members (
uid INTEGER PRIMARY KEY AUTOINCREMENT,
guild_id INTEGER NOT NULL,
user_id INTEGER NOT NULL
);
""")
    StorageManager.db.commit()
    StorageManager.initialized = True


# db storage part (scary)


def add_or_update_corpus(corpus:Corpus) -> None:
    if not StorageManager.initialized:
        raise exceptions.NotInitializedError
    StorageManager.cursor.execute(
        """INSERT OR IGNORE INTO corpuses (user_id, channel_id) VALUES (?, ?)""",
        (corpus.user_id, corpus.channel_id),
    )
    StorageManager.cursor.execute(
        """UPDATE corpuses SET corpus = ?, last_update = ? WHERE user_id == ? AND channel_id == ?""",
        (corpus.chain, corpus.last_update, corpus.user_id, corpus.channel_id),
    )
    StorageManager.db.commit()




def get_corpuses(user_id: int) -> dict[int, Corpus]:
    """Get a dict with format {channel_id:corpus}.

    Returns:
        Exactly that.

    Raises:
        exceptions.NotInitializedError: the database was not initialized with storage.init().

    """
    if not StorageManager.initialized:
        raise exceptions.NotInitializedError
    StorageManager.cursor.execute(
        """SELECT * FROM corpuses WHERE user_id == ?""",
        (user_id,),
    )

    rows: list[sqlite3.Row] = StorageManager.cursor.fetchall()
    out: dict[int, Corpus] = {
        i["channel_id"]: Corpus(
            chain=i["corpus"],
            user_id=user_id,
            channel_id=i["channel_id"],
            last_update=i["last_update"]
            if i["last_update"] is not None
            else 1420070401,
        )
        for i in rows
    }
    return out


def remove_corpus(user_id: int, channel_id: int) -> None:
    if not StorageManager.initialized:
        raise exceptions.NotInitializedError
    StorageManager.cursor.execute(
        """DELETE FROM corpuses WHERE channel_id == ? AND user_id == ?""",
        (channel_id, user_id),
    )
    StorageManager.db.commit()


def row_to_dict(row: sqlite3.Row):
    new_dict: dict = {}
    for i in row.keys():  # kys ruff this time i'm right you can't just remove .keys()  # ruff: ignore[in-dict-keys]
        new_dict[i] = row[i]
    return new_dict


def has_guild(guild_id: int):
    if not StorageManager.initialized:
        raise exceptions.NotInitializedError
    StorageManager.cursor.execute(
        """SELECT * FROM guilds WHERE guild_id == ?""", (guild_id,)
    )
    return len(StorageManager.cursor.fetchall()) > 0


def add_trusted(guild_id: int, user_id: int) -> None:
    if not StorageManager.initialized:
        raise exceptions.NotInitializedError
    StorageManager.cursor.execute(
        """INSERT INTO trusted_members (guild_id, user_id) VALUES (?, ?)""",
        (guild_id, user_id),
    )
    StorageManager.db.commit()


def remove_trusted(guild_id: int, user_id: int) -> None:
    if not StorageManager.initialized:
        raise exceptions.NotInitializedError
    StorageManager.cursor.execute(
        """DELETE FROM trusted_members WHERE guild_id == ? AND user_id == ?""",
        (guild_id, user_id),
    )
    StorageManager.db.commit()


def get_trusted(guild_id: int) -> list[int]:
    if not StorageManager.initialized:
        raise exceptions.NotInitializedError
    StorageManager.cursor.execute(
        """SELECT * FROM trusted_members WHERE guild_id == ?""",
        (guild_id,),
    )
    rows: list[sqlite3.Row] = StorageManager.cursor.fetchall()
    out: list[int] = [i["user_id"] for i in rows]
    return out


def add_guild(
    guild_id: int,
    new_channel_category_id: int = 0,
    *,
    personal_channels_enabled: bool = False,
    no_ping_replies_enabled: bool = False,
    unprompted_no_ping_replies_enabled: bool = False,
):
    if not StorageManager.initialized:
        raise exceptions.NotInitializedError
    StorageManager.cursor.execute(
        """INSERT INTO guilds (guild_id, new_channel_category_id, personal_channels_enabled, no_ping_replies_enabled, unprompted_no_ping_replies_enabled) VALUES (?, ?, ?, ?, ?)""",
        (
            guild_id,
            new_channel_category_id,
            int(personal_channels_enabled),
            int(no_ping_replies_enabled),
            int(unprompted_no_ping_replies_enabled),
        ),
    )
    StorageManager.db.commit()


def get_guild(guild_id: int) -> dict:
    if not StorageManager.initialized:
        raise exceptions.NotInitializedError
    StorageManager.cursor.execute(
        """SELECT * FROM guilds WHERE guild_id == ?""", (guild_id,)
    )
    return row_to_dict(StorageManager.cursor.fetchall()[0])


def set_guild(guild_id: int, prop: str, value: Any) -> None:
    """Set a setting for a guild.

    Note:
        `prop` is immediately passed into sql without any sanitization.
        `value` should be an sqlite3 compatible type.

    Raises:
        exceptions.NotInitializedError: the database was not initialized with storage.init().

    """
    if not StorageManager.initialized:
        raise exceptions.NotInitializedError
    StorageManager.cursor.execute(
        f"""UPDATE guilds
         SET {prop} == :value
         WHERE guild_id == :guild_id""",
        {
            "value": value,
            "guild_id": guild_id,
        },
    )
    StorageManager.db.commit()


def add_alias(name: str, content: str, guild_id: int) -> None:
    if not StorageManager.initialized:
        raise exceptions.NotInitializedError
    StorageManager.cursor.execute(
        """INSERT INTO aliases (guild_id, name, content) VALUES (?, ?, ?)""",
        (guild_id, name, content),
    )
    StorageManager.db.commit()


def remove_alias(name: str, guild_id: int) -> None:
    if not StorageManager.initialized:
        raise exceptions.NotInitializedError
    StorageManager.cursor.execute(
        """DELETE FROM aliases WHERE guild_id == ? AND name == ?""",
        (guild_id, name),
    )
    StorageManager.db.commit()


def get_aliases(guild_id: int) -> dict[str, str]:
    if not StorageManager.initialized:
        raise exceptions.NotInitializedError
    StorageManager.cursor.execute(
        """SELECT * FROM aliases WHERE guild_id == ?""",
        (guild_id,),
    )
    out: dict[str, str] = {}
    rows: list[sqlite3.Row] = StorageManager.cursor.fetchall()
    for i in rows:
        out[i["name"]] = i["content"]
    return out


def add_kirky_message(message: str, guild_id: int) -> None:
    if not StorageManager.initialized:
        raise exceptions.NotInitializedError
    StorageManager.cursor.execute(
        """INSERT INTO kirky_messages (guild_id, message) VALUES (?, ?)""",
        (guild_id, message),
    )
    StorageManager.db.commit()


def get_kirky_message(guild_id: int) -> str | None:
    if not StorageManager.initialized:
        raise exceptions.NotInitializedError
    StorageManager.cursor.execute(
        """SELECT message FROM kirky_messages WHERE guild_id == ? ORDER BY RANDOM() LIMIT 1;""",
        (guild_id,),
    )
    result = StorageManager.cursor.fetchone()
    if result is None:
        return None
    return result[0]


def uid_to_guild_id(uid: int) -> int:
    if not StorageManager.initialized:
        raise exceptions.NotInitializedError
    StorageManager.cursor.execute(
        """SELECT guild_id FROM guilds WHERE uid == ?""", (uid,)
    )
    return StorageManager.cursor.fetchall()[0][0]


def guild_id_to_uid(guild_id: int) -> int:
    if not StorageManager.initialized:
        raise exceptions.NotInitializedError
    StorageManager.cursor.execute(
        """SELECT uid FROM guilds WHERE guild_id == ?""", (guild_id,)
    )
    return StorageManager.cursor.fetchall()[0][0]
