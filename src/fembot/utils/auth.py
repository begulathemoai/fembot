import functools
from collections.abc import Callable
from enum import Enum
from typing import Any

import discord

from . import globals


class PermissionLevel(Enum):
    """Quantifies the level of member's permissions."""

    BOT_BANNED = -10
    """Member was banned from using the bot on all servers."""
    SERVER_BANNED = -5
    """Member was banned from using the bot on the current server."""
    MEMBER = 0
    """Default member perms."""
    TRUSTED_MEMBER = 5
    """Member with extra perms."""
    MOD = 10
    """Member has the manage messages permission."""
    ADMIN = 15
    """Member is a server admin."""
    SERVER_OWNER = 20
    """Member owns the current server."""
    BOT_OWNER = 25
    """Member owns the current fembot instance."""

    def __hash__(self) -> int:
        return self.value

    def __eq__(self, __value: object, /) -> bool:
        if type(__value) is PermissionLevel:
            return self.value == __value.value
        if type(__value) is int:
            return self.value == __value
        msg = f"PermissionLevel can't be compared with {type(__value).__name__}"
        raise TypeError(
            msg,
        )

    def __gt__(self, __value: object, /) -> bool:
        if type(__value) is PermissionLevel:
            return self.value > __value.value
        if type(__value) is int:
            return self.value > __value
        msg = f"PermissionLevel can't be compared with {type(__value).__name__}"
        raise TypeError(
            msg,
        )

    def __ge__(self, __value: object, /) -> bool:
        if type(__value) is PermissionLevel:
            return self.value >= __value.value
        if type(__value) is int:
            return self.value >= __value
        msg = f"PermissionLevel can't be compared with {type(__value).__name__}"
        raise TypeError(
            msg,
        )

    def __le__(self, __value: object, /) -> bool:
        if type(__value) is PermissionLevel:
            return self.value <= __value.value
        if type(__value) is int:
            return self.value <= __value
        msg = f"PermissionLevel can't be compared with {type(__value).__name__}"
        raise TypeError(
            msg,
        )

    def __lt__(self, __value: object, /) -> bool:
        if type(__value) is PermissionLevel:
            return self.value < __value.value
        if type(__value) is int:
            return self.value < __value
        msg = f"PermissionLevel can't be compared with {type(__value).__name__}"
        raise TypeError(
            msg,
        )


async def get_highest_permission(
    member: discord.Member | discord.User, guild: discord.Guild,
) -> PermissionLevel:
    if member.id == globals.owner_id:
        return PermissionLevel.BOT_OWNER
    if member.id == guild.owner_id:
        return PermissionLevel.SERVER_OWNER
    if (
        (type(member) is discord.Member
        and member.guild_permissions.administrator)
        or (
            type(member) is discord.User
            and (await guild.fetch_member(member.id)).guild_permissions.administrator
        )
    ):
        return PermissionLevel.ADMIN
    if (
        (type(member) is discord.Member
        and member.guild_permissions.manage_messages)
        or (
            type(member) is discord.User
            and (await guild.fetch_member(member.id)).guild_permissions.manage_messages
        )
    ):
        return PermissionLevel.MOD
    if member.id in globals.bot_banned_users:
        return PermissionLevel.BOT_BANNED
    if member.id in globals.guilds[guild.id].trusted_members:
        return PermissionLevel.TRUSTED_MEMBER
    return PermissionLevel.MEMBER


def auth(
    auth_level: PermissionLevel = PermissionLevel.MEMBER, ephemeral: bool | None = None,
) -> Callable:
    def actual_decorator(func:Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any):
            interaction: discord.Interaction

            if (
                "interaction" in kwargs
                and type(kwargs["interaction"]) is discord.Interaction
            ):
                interaction = kwargs["interaction"]
            elif len(args) > 0 and type(args[0]) is discord.Interaction:
                interaction = args[0]
            else:
                msg = 'a Discord Interaction should be given either as the first argument, or as a keyword argument named "interaction".'
                raise TypeError(
                    msg,
                )

            if not globals.is_guild_allowed(interaction.guild_id):
                await interaction.response.send_message(
                    "this fembot instance is not available on this server.",
                    ephemeral=True,
                )
                return True

            user_level: PermissionLevel = await get_highest_permission(
                interaction.user, interaction.guild,
            )
            if user_level == PermissionLevel.BOT_BANNED:
                await interaction.response.send_message(
                    "you have been banned from this fembot instance. send a dm to its owner if you think something's wrong.",
                    ephemeral=True,
                )
                return True
            if user_level == PermissionLevel.SERVER_BANNED:
                await interaction.response.send_message(
                    "this server removed your access to fembot. get in touch with the owner if you think something's wrong.",
                    ephemeral=True,
                )
                return True
            if user_level.value < auth_level.value:
                await interaction.response.send_message(
                    f"you don't have the necessary permissions to run this command. minimum permissions : {auth_level.name}; your permissions : {user_level.name}",
                    ephemeral=True,
                )
                return True
            if not globals.ready:
                await interaction.response.send_message(
                    "fembot is still starting, please wait...",
                    ephemeral=True,
                )
                return True

            actual_ephemeral: bool = False
            if ephemeral is bool:
                actual_ephemeral = ephemeral

            if (
                ephemeral == None
                and "ephemeral" in kwargs
                and type(kwargs["ephemeral"]) is bool
            ):
                actual_ephemeral = kwargs["ephemeral"]

            await interaction.response.send_message(
                "Command authenticated...", ephemeral=actual_ephemeral,
            )

            try:
                out = await func(*args, **kwargs)
            except Exception as e:
                err_out = (
                    f"fembot encountered an error :\n**{type(e).__name__}** : {e!s}"
                )
                if globals.owner_id != -1:
                    err_out += f"\n-# ||<@{globals.owner_id}>||"
                else:
                    err_out += "\n-# ||no owner id specified||"
                await interaction.edit_original_response(content=err_out)
                raise
            return out

        return wrapper

    return actual_decorator
