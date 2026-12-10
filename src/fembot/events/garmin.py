# contrary to v2, i'm going to separate the logic for message responses from the logic for garmin commands
import datetime as dt
import time

import discord

from fembot.utils import auth, globals, utils


async def kill(message: discord.Message, time: dt.timedelta) -> bool:
    """ok garmin...... kill this man :sad:"""

    if message.type != discord.MessageType.reply:
        await message.reply("this message is NOT a reply\nyour execution date is : tomorrow")
        return False
    if message.reference is None:
        await message.reply("this reply doesn't reference a message (ballz ????)")
        return False
    if (type(message.author) is discord.User):
        await message.reply("the user has escaped")
        return False
    resolved = message.reference.resolved
    if type(resolved) is not discord.Message:
        await message.reply("the user has escaped")
        return False
    if globals.client.user is None:
        await message.reply("# HOW")
        return False
    if type(resolved.author) is not discord.Member:
        await message.reply("# WHY")
        return False

    if resolved.author.id == globals.client.user.id:
        await message.reply("i'm crine :sob:")
        return False
    if resolved.author.guild_permissions.administrator:
        await message.reply("are you lwk stupid")
        return False

    await resolved.author.timeout(time)
    return True


class GarminParser:
    token_list: list[str]
    current_token = -1
    message: discord.Message

    def consume_token(self, amount: int = 1) -> str:

        token_added = 0
        out = ""
        while (
            amount < 0 and self.current_token + token_added < len(self.token_list)
        ) or (
            token_added < amount
            and self.current_token + token_added < len(self.token_list) - 1
        ):
            token_added += 1
            out += self.token_list[self.current_token + token_added] + " "

        self.current_token += token_added

        return out.strip()

    async def check_perms(self, perms: auth.PermissionLevel) -> bool:
        if self.message.guild is None:
            return False
        user_perms: auth.PermissionLevel = await auth.get_highest_permission(
            self.message.author, self.message.guild
        )
        if user_perms.value >= perms.value:
            return True
        else:
            await self.message.reply(
                content=f"random kid :sob: (you need `{perms.name}` perms but you only have `{user_perms.name}`)"
            )
            return False

    def __init__(self, message: discord.Message) -> None:
        self.message = message
        self.token_list = message.content.split()

    async def process(self) -> None:
        print("processing WHY")
        if self.message.guild is not discord.Guild:
            await self.message.reply(
                "HOW"
            )
        try:
            if self.consume_token().lower() != "ok":
                return
            if self.consume_token().lower() != "garmin":
                return
            match self.consume_token():
                case "kill":
                    if not await self.check_perms(auth.PermissionLevel.MOD):
                        return
                    if await kill(self.message, dt.timedelta(hours=1)):
                        await self.message.reply(
                            "sending in firing squad....... user has been timed out for an hour."
                        )
                    return
                case "triple":
                    if self.consume_token(3) != "dog death barrage":
                        return
                    if not await self.check_perms(auth.PermissionLevel.TRUSTED_MEMBER):
                        return
                    if await kill(self.message, dt.timedelta(minutes=1)):
                        await self.message.reply(
                            "... timed out user for a minute.",
                            file=discord.File(globals.TRIPLE_DOG_DEATH_BARRAGE),
                        )
                case "stfu":
                    if not await self.check_perms(auth.PermissionLevel.TRUSTED_MEMBER):
                        return
                    globals.guilds[self.message.guild.id].stfu_timestamp = int(
                        time.time() + 60 * 60
                    )
                    await self.message.reply(
                        "\\:( i'll be quiet for an hour :wilted_rose:"
                    )
                    return
                case "unstfu":
                    if not await self.check_perms(auth.PermissionLevel.TRUSTED_MEMBER):
                        return
                    globals.guilds[self.message.guild.id].stfu_timestamp = 0
                    await self.message.reply("stupit")
                    return
                case "list-aliases":
                    if not await self.check_perms(auth.PermissionLevel.TRUSTED_MEMBER):
                        return
                    out = ""
                    for i in globals.guilds[self.message.guild.id].aliases:
                        out += f"**{i}** : {utils.make_x_chars_long(globals.guilds[self.message.guild.id].aliases[i], 50)}\n"
                    await self.message.reply(
                        out if out != "" else "There are no registered aliases."
                    )
                case "add-alias":
                    if not await self.check_perms(auth.PermissionLevel.MOD):
                        return
                    name = self.consume_token()
                    if name == "":
                        await self.message.reply(
                            "no name provided for alias\n-> format should be `ok garmin add-alias <name> <content>`"
                        )
                        return
                    content = self.message.content.removeprefix(
                        "ok garmin add-alias " + name
                    ).removeprefix(" ")
                    if content == "":
                        await self.message.reply(
                            "no content provided for alias\n-> format should be `ok garmin add-alias <name> <content>`"
                        )
                        return
                    if globals.guilds[self.message.guild.id].add_alias(name, content):
                        await self.message.reply("alias added successfully")
                        return
                    else:
                        await self.message.reply("this alias was already defined")
                        return
                case "remove-alias":
                    if not await self.check_perms(auth.PermissionLevel.MOD):
                        return
                    name = self.consume_token()
                    if name == "":
                        await self.message.reply(
                            "no name provided for alias to remove\n-> format should be `ok garmin remove-alias <name>`"
                        )
                        return
                    if globals.guilds[self.message.guild.id].remove_alias(name):
                        await self.message.reply("alias removed successfully")
                        return
                    else:
                        await self.message.reply("this alias does not exist")
                        return
                case "make-trusted":
                    if not await self.check_perms(auth.PermissionLevel.MOD):
                        return
                    id: int
                    try:
                        id = int(self.consume_token())
                    except TypeError:
                        await self.message.reply("No ID could be read.")
                        return
                    if globals.guilds[self.message.guild.id].add_trusted(id):
                        await self.message.reply(
                            f"The user with id `{id}` was added to the trusted users list."
                        )
                        return
                    else:
                        await self.message.reply(
                            f"The user with id `{id}` is already a trusted user."
                        )
                        return
                case "demake-trusted":
                    if not await self.check_perms(auth.PermissionLevel.MOD):
                        return
                    id: int
                    try:
                        id = int(self.consume_token())
                    except TypeError:
                        await self.message.reply("No ID could be read.")
                        return
                    if globals.guilds[self.message.guild.id].remove_trusted(id):
                        await self.message.reply(
                            f"The user with id `{id}` was removed from the trusted users list."
                        )
                        return
                    else:
                        await self.message.reply(
                            f"The user with id `{id}` wasn't a trusted user."
                        )
                        return
                case "help":
                    out: str = ""
                    user_perms: auth.PermissionLevel = (
                        await auth.get_highest_permission(
                            self.message.author, self.message.guild
                        )
                    )
                    if user_perms < auth.PermissionLevel.MEMBER:
                        out += "You Are Banned From Fembot."
                    if user_perms >= auth.PermissionLevel.MEMBER:
                        out += """`MEMBER` commands :
`ok garmin HELP`
    -> displays this message\n\n"""
                    if user_perms >= auth.PermissionLevel.TRUSTED_MEMBER:
                        out += """`TRUSTED_MEMBER` commands :
`ok garmin stfu`
    -> makes fembot not reply to messages for an hour
`ok garmin unstfu`
    -> cancels the previous command
`ok garmin triple dog death barrage`
    -> mutes the user the og message is replying to for a minute\n\n"""
                    if user_perms >= auth.PermissionLevel.MOD:
                        out += """`MOD` commands :
`ok garmin kill`
    -> mutes the user the og message is replying to for an hour
`ok garmin add-alias <name> <content>`
    -> adds an alias named <name> with content <content> that can be called back using `.<name>`
`ok garmin remove-alias <name>`
    -> removes the alias named <name> if it exists
`ok garmin list-aliases`
    -> returns all registered aliases
`ok garmin make-trusted <id>`
    -> adds the user of id <id> to the list of trusted members.
`ok garmin demake-trusted <id>`
    -> removes the user of id <id> from the list of trusted members.\n\n"""
                    if user_perms >= auth.PermissionLevel.ADMIN:
                        out += """`ADMIN` commands :
`ok garmin list-settings`
    -> shows the available server settings and their values
`ok garmin edit-setting <setting> <new-value>`
    -> edits the server setting <setting> and sets it to <new-value>\n\n"""

                    await self.message.reply(content=out)
                    return
                case _:
                    await self.message.reply(content="what")
                    return
        except Exception as e:
            await self.message.reply(
                content=f"This garmin command has encountered an error\n **{type(e).__name__}**: {e!s}"
            )
            raise
