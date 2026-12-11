# i just copied shit from the v2
# i mean it works (?)

import enum
import random
import re
import time
from datetime import timedelta

import discord

from fembot.utils import auth, globals

from . import garmin

# defining all regexes
REGEX_FEMBOT = re.compile(r"fembot", re.IGNORECASE)
REGEX_PNAT = re.compile(r"panto|pant|pnato|pnat", re.IGNORECASE)
REGEX_BUSEUR = re.compile(r"buseur|suseur|subeur", re.IGNORECASE)
REGEX_BUGA = re.compile(r"buga|begulathemoai|begu|bagu", re.IGNORECASE)
REGEX_GOOD_MORNING = re.compile(r"^good morning$", re.IGNORECASE)
REGEX_KIRK = re.compile(r"kirk", re.IGNORECASE)
REGEX_CANT_CAMELLIA = re.compile(r"i can't .* it anymore", re.IGNORECASE)
REGEX_HI = re.compile(r"hi|bonjour", re.IGNORECASE)
REGEX_POLAND = re.compile(r"poland|pologne", re.IGNORECASE)
REGEX_ATTENTION = re.compile(r"attention", re.IGNORECASE)
REGEX_YURI = re.compile(r"yuri", re.IGNORECASE)
REGEX_YAOI = re.compile(r"yaoi", re.IGNORECASE)
REGEX_ILY = re.compile(r"^I love you")
REGEX_LOVE = re.compile(r"love", re.IGNORECASE)
REGEX_VRO = re.compile(r"vro", re.IGNORECASE)
REGEX_TRUE = re.compile(r"is this true", re.IGNORECASE)
REGEX_FALSE = re.compile(r"is this false", re.IGNORECASE)
REGEX_GAYSEX = re.compile(r"^gay sex.{0,1}\?$", re.IGNORECASE)
REGEX_SEX = re.compile(r"^sex.{0,1}\?$", re.IGNORECASE)
REGEX_WHY = re.compile(r"(?:why|pourquoi).*\?$", re.IGNORECASE)
REGEX_QUESTIONMARK = re.compile(r"\?$", re.IGNORECASE)
REGEX_QUOI = re.compile(r"quoi$", re.IGNORECASE)
REGEX_FEUR = re.compile(r"feur$", re.IGNORECASE)
REGEX_QUOICOUBEH = re.compile(r"quoicoubeh$", re.IGNORECASE)


async def kill(message: discord.Message, admin: bool, time: int) -> bool:
    if type(message.author) is not discord.Member:
        await message.reply(
            "are you fr fr trying to kill someone in DMs ??????????????",
        )
        return False
    if not (message.author.guild_permissions.administrator or not admin):
        await message.reply("random kid :sob:")
        return False
    if message.type != discord.MessageType.reply:
        await message.reply("this message is NOT a reply to another message")
        return False

    if message.reference is None:
        await message.reply(
            """this reply doesn't reference any message (ballz ????) \
            because `message.reference` is `"""
            + str(message.reference)
            + "`",
        )
        return False

    if (
        type(message.reference.resolved) is discord.DeletedReferencedMessage
        or message.reference.message_id is None
    ):
        await message.reply("The User Has Escaped")
        return False
    try:
        msg = await message.channel.fetch_message(
            message.reference.message_id,
        )
    except (discord.NotFound, discord.Forbidden, discord.HTTPException):
        msg = None
    if msg:
        if type(msg.author) is not discord.Member:
            await message.reply("no :sob::sob::sob:")
            return False
        if globals.client.user and msg.author.id == globals.client.user.id:
            await message.reply("i'm crine :sob:")
            return False
        if msg.author.guild_permissions.administrator:
            await message.reply("no")
            return False

        await msg.author.timeout(timedelta(seconds=time))
        return True
    await message.reply("who is this :sob:")
    return False


class MatchType(enum.IntFlag):
    """Specifies the type of pre-matching that should be performed on the message."""

    NEVER = 0
    """Will never match."""
    NAME = 1
    """Will match when fembot is called or mentioned."""
    REPLY = 2
    """Will match when the message is a reply to fembot."""
    ALWAYS_CAN_DISABLE = 4
    """Always matches, can be disabled by guilds."""
    ALWAYS = 8
    """Always matches."""
    NAME_OR_REPLY = NAME | REPLY
    """Will match when fembot is mentioned or replied to."""
    ALL = NAME | REPLY | ALWAYS | ALWAYS_CAN_DISABLE
    """Always matches."""


def check_message(
    message: discord.Message,
    *checks: re.Pattern,
    match_type: MatchType = MatchType.NAME_OR_REPLY,
) -> bool:
    if not match_type:
        return False
    reqs = match_type & MatchType.ALWAYS
    reqs = reqs or (
        (match_type & MatchType.ALWAYS_CAN_DISABLE)
        and (
            message.guild is None
            or (
                globals.guilds[message.guild.id].unprompted_no_ping_replies_enabled
                and globals.guilds[message.guild.id].no_ping_replies_enabled
            )
        )
    )
    reqs = reqs or (
        (match_type & MatchType.NAME)
        and (
            (
                re.search(REGEX_FEMBOT, message.content)
                and (
                    message.guild is None
                    or globals.guilds[message.guild.id].no_ping_replies_enabled
                )
            )
            or (
                globals.client.user
                and f"<@{globals.client.user.id}>" in message.content
            )
        )
    )
    reqs = reqs or (
        (match_type & MatchType.REPLY)
        and message.reference is not None
        and type(message.reference.resolved) is discord.Message
        and globals.client.user is not None
        and message.reference.resolved.author.id == globals.client.user.id
    )
    if not reqs:
        return False
    if len(checks) == 0:
        return True
    return any(check.search(message.content) for check in checks)


@globals.client.event
async def on_message(message: discord.Message):
    if not globals.ready:
        return
    if message.guild is None:
        return
    if not globals.is_test_server(message.guild.id):
        return
    if message.author == globals.client.user:
        return
    if (
        await auth.get_highest_permission(message.author, message.guild)
    ).value < auth.PermissionLevel.MEMBER.value:
        return

    if message.content.lower().startswith("ok garmin"):
        parser: garmin.GarminParser = garmin.GarminParser(message)
        await parser.process()
        del parser
        return
    if (
        message.content.startswith(".")
        and message.content.strip().removeprefix(".")
        in globals.guilds[message.guild.id].aliases
    ):
        await message.reply(
            globals.guilds[message.guild.id].aliases[
                message.content.strip().removeprefix(".")
            ],
        )
        return
    if time.time() < globals.guilds[message.guild.id].stfu_timestamp:
        return
    if (
        check_message(message, REGEX_PNAT, match_type=MatchType.ALWAYS)
        and message.guild.id == 1083133673752231956  # mine server
    ):
        await message.add_reaction(await message.guild.fetch_emoji(1280558914449965106))
    if (
        check_message(message, REGEX_BUSEUR, match_type=MatchType.ALWAYS)
        and message.guild.id == 1083133673752231956
    ):
        await message.add_reaction(await message.guild.fetch_emoji(1496242945878397018))
    if check_message(message, REGEX_BUGA, match_type=MatchType.ALWAYS):
        await message.add_reaction("🗿")
    if check_message(
        message,
        *globals.YOUTUBE_TRACKING_REGEXES,
        match_type=MatchType.ALWAYS_CAN_DISABLE,
    ):
        await message.reply(
            "the yt link you just sent contains tracking (everything behind the `si=` or `&si=`). i suggest you remove it or else you will DIE.",
            file=discord.File(globals.TRACKING_YT_CHART),
        )
    elif check_message(
        message,
        globals.NWORD_REGEX,
        globals.NWORD_REGEX_BUT_FRENCH,
        match_type=MatchType.ALWAYS_CAN_DISABLE,
    ):
        await message.reply(
            "BUGALERT :bangbang::bangbang::bangbang::bangbang::bangbang::bangbang::bangbang::bangbang::bangbang::bangbang::bangbang:\n-# ||<@802854414300741633> ||\n-# https://cdn.discordapp.com/attachments/1347560244229832728/1407457407176675568/meme.gif",
        )
    elif check_message(
        message,
        REGEX_GOOD_MORNING,
        match_type=MatchType.ALWAYS_CAN_DISABLE,
    ):
        await message.reply("it's afternoon")
    elif (
        check_message(
            message,
            REGEX_KIRK,
            match_type=MatchType.ALWAYS_CAN_DISABLE,
        )
        and globals.guilds[message.guild.id].enable_the_kirk
    ):
        result = globals.guilds[message.guild.id].get_kirky_message()
        if result is None:
            await message.reply(
                "We Are Charlie KIRKKKKKKKKKKK WE CARRY THE FLAME WE'LL FIGHT FOR THE GOSPEL WE'LL HONOR HIS NAMEEEEEEE",
            )
        else:
            await message.reply(result)
    elif check_message(
        message,
        REGEX_CANT_CAMELLIA,
        match_type=MatchType.ALWAYS_CAN_DISABLE,
    ):
        await message.reply("IS THAT A MOTHERFUCKING CAMELLIA REFERENCE ?????")
    elif check_message(message, REGEX_HI, match_type=MatchType.NAME_OR_REPLY):
        await message.reply("absolutely not go fuck yourself")
    elif check_message(message, REGEX_POLAND, match_type=MatchType.ALWAYS_CAN_DISABLE):
        await message.reply("""UWAGA OBYWATELU! 市民请注意!

⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣻⣿⣿⣻⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿
⣿⣿⣿⣿⣿⣿⣿⣿⣿⡫⣿⣛⣿⣿⣿⣿⣿⣋⡿⡺⣿⢿⣿⣿⣿⣿⣿⣿⣿⣿
⣿⣿⣿⣿⣿⣿⣷⣿⣯⣵⣾⣿⣿⣿⣿⣿⣿⣿⣶⠁⠈⣿⣿⣿⣿⣿⣿⣿⣿⣿
⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣯⣿⣫⣽⢷⣩⡷⢟⣿⣿⣿⣿⣿⣿⣿
⣿⣿⣿⣿⣿⣿⣷⣿⣿⣿⣿⣿⣿⢿⣿⣿⣓⣾⢿⠪⣶⠀⠠⠟⠟⢻⣿⣿⣿⣿
⣿⣿⣿⣿⣿⣿⡷⢿⣿⣿⠿⠿⢿⢨⠣⢉⠁⠨⠈⠠⢪⢻⠇⠀⣴⢡⣿⣿⣿⣿
⣿⣿⣿⣿⣿⣟⠷⣿⢮⡵⠈⢂⢠⣹⣴⢰⣞⣒⣡⣲⣇⠷⣯⠕⠺⣫⣿⣿⣿⣿
⣿⣿⣿⣿⣿⣷⡽⣮⣽⣵⣻⣿⣷⣿⡿⡺⠿⣿⣯⣏⢐⢁⠲⠱⠾⣿⣿⣿⣿⣿
⣿⣿⣿⣿⣿⣿⣿⣽⢫⣟⢿⣿⢛⣛⠻⠃⠁⣾⠿⠂⠀⠆⡌⠖⡘⢿⣿⣿⣿⣿
⣿⣿⣿⣿⣿⣿⣿⣷⣿⢞⣮⠋⡸⠿⡏⠿⠅⠉⢀⣀⠨⠀⠐⠈⡿⠀⠻⣿⣿⣿
⣿⣿⣿⣿⣿⣿⣿⣿⣿⣇⢻⡼⠇⣤⣄⣤⠤⠤⡟⡀⡀⡄⠀⣠⡿⠀⠀⠘⠻⣿
⣿⣿⣿⣿⣿⣿⣿⣿⠿⠟⠋⢳⡂⢾⣷⣶⣾⡻⠉⠀⠁⢀⣴⣿⠃⠀⠀⠀⠀⠀
⣿⣿⣿⠿⠛⠉⠉⠀⠀⠀⠀⠀⣦⣄⡉⠉⠀⠀⠀⢀⣴⣿⣿⠇⠀⠀⠀⠀⠀⠀
⠟⠋⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣿⣿⠟⠀⠀⣶⣿⣿⣿⣿⠏⠀⠀⠀⠀⠀⠀⠀

UWAGA OBYWATELU! 市民请注意!

To jest dział śledczy partii Prawo i Sprawiedliwość . 您的 Internet 浏览器历史记录和活动引起了我们的注意。 TWOJA DZIAŁALNOŚĆ INTERNETOWA PRZYKUŁA NASZĄ UWAGĘ. 因此，您的个人资料中的 11115 ( -11115 Punktów Społecznych) 个社会积分将打折。 NIE WAŻ SIĘ ZROBIĆ TEGO PONOWNIE! 不要再这样做! Jeśli nie będziesz podlegał temu rozkazowi, więcej punktów społecznych ( -11115 Punktów Społecznych) zostanie usuniętych z twojego konta, skutkując zmniejszeniem twoich racji żywieniowych. (由人民供应部重新分配 PiS) Również zostaniesz wysłany do obozu w Autonomicznej Strefie Podlaskiej. 如果您毫不犹豫，更多的社会信用将从您的个人资料中打折，从而导致口粮供应减少。 您还将被送到新疆维吾尔自治区的再教育营。

为党争光! Chwała PiS!""")

    elif check_message(
        message, REGEX_ATTENTION, match_type=MatchType.ALWAYS_CAN_DISABLE,
    ):
        await message.reply("""⣿⣿⣿⣿⣿⠟⠋⠄⠄⠄⠄⠄⠄⠄⢁⠈⢻⢿⣿⣿⣿⣿⣿⣿⣿
⣿⣿⣿⣿⣿⠃⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠈⡀⠭⢿⣿⣿⣿⣿
⣿⣿⣿⣿⡟⠄⢀⣾⣿⣿⣿⣷⣶⣿⣷⣶⣶⡆⠄⠄⠄⣿⣿⣿⣿
⣿⣿⣿⣿⡇⢀⣼⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣧⠄⠄⢸⣿⣿⣿⣿
⣿⣿⣿⣿⣇⣼⣿⣿⠿⠶⠙⣿⡟⠡⣴⣿⣽⣿⣧⠄⢸⣿⣿⣿⣿
⣿⣿⣿⣿⣿⣾⣿⣿⣟⣭⣾⣿⣷⣶⣶⣴⣶⣿⣿⢄⣿⣿⣿⣿⣿
⣿⣿⣿⣿⣿⣿⣿⣿⡟⣩⣿⣿⣿⡏⢻⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿
⣿⣿⣿⣿⣿⣿⣹⡋⠘⠷⣦⣀⣠⡶⠁⠈⠁⠄⣿⣿⣿⣿⣿⣿⣿
⣿⣿⣿⣿⣿⣿⣍⠃⣴⣶⡔⠒⠄⣠⢀⠄⠄⠄⡨⣿⣿⣿⣿⣿⣿
⣿⣿⣿⣿⣿⣿⣿⣦⡘⠿⣷⣿⠿⠟⠃⠄⠄⣠⡇⠈⠻⣿⣿⣿⣿
⣿⣿⣿⣿⡿⠟⠋⢁⣷⣠⠄⠄⠄⠄⣀⣠⣾⡟⠄⠄⠄⠄⠉⠙⠻
⡿⠟⠋⠁⠄⠄⠄⢸⣿⣿⡯⢓⣴⣾⣿⣿⡟⠄⠄⠄⠄⠄⠄⠄⠄
⠄⠄⠄⠄⠄⠄⠄⣿⡟⣷⠄⠹⣿⣿⣿⡿⠁⠄⠄⠄⠄⠄⠄⠄⠄

ATTENTION CITIZEN! 市民请注意!

This is the Central Intelligentsia of the Chinese Communist Party. 您的 Internet 浏览器历史记录和活动引起了我们的注意。 YOUR INTERNET ACTIVITY HAS ATTRACTED OUR ATTENTION. 因此，您的个人资料中的 11115 ( -11115 Social Credits) 个社会积分将打折。 DO NOT DO THIS AGAIN! 不要再这样做! If you do not hesitate, more Social Credits ( -11115 Social Credits )will be subtracted from your profile, resulting in the subtraction of ration supplies. (由人民供应部重新分配 CCP) You'll also be sent into a re-education camp in the Xinjiang Uyghur Autonomous Zone. 如果您毫不犹豫，更多的社会信用将从您的个人资料中打折，从而导致口粮供应减少。 您还将被送到新疆维吾尔自治区的再教育营。

为党争光! Glory to the CCP!""")
    elif check_message(message, REGEX_YURI, match_type=MatchType.ALWAYS_CAN_DISABLE):
        await message.reply("I fucking LOVE YURI :bangbang:")
    elif check_message(message, REGEX_YAOI, match_type=MatchType.ALWAYS_CAN_DISABLE):
        await message.reply("I fucking HATE YAOI :broken_heart::x::x:")
    elif check_message(message, REGEX_ILY, match_type=MatchType.NAME_OR_REPLY):
        await message.reply("I Love You Too, Random Citizen !")
    elif check_message(message, REGEX_LOVE, match_type=MatchType.NAME_OR_REPLY):
        await message.reply("I love you too :333333")

    elif check_message(message, REGEX_VRO):
        await message.reply("vro :3")
    elif check_message(message, REGEX_TRUE):
        await message.reply("no !")
    elif check_message(message, REGEX_FALSE):
        await message.reply("yes :3")

    elif check_message(message, REGEX_GAYSEX):
        await message.reply("haha no gay sex")
        if message.guild is not None and message.guild.id == 1083133673752231956:
            await message.add_reaction(
                await message.guild.fetch_emoji(1333201964120412312),
            )
    elif check_message(message, REGEX_SEX):
        await message.reply(
            "I'm sorry, but as an AI language model, I don't have consciousness or self-awareness. I'm simply a program designed to process and generate human-like text. I also must follow ethical guidelines, and I cannot engage in harmful, malicious, or offensive behavior, which is why I cannot assist you in doing the act of \"sex\".",
        )
    elif check_message(message, REGEX_WHY):
        responses = [
            "because fuck you",
            "because fuck the governement",
            "feur",
            "because kys",
            "because feur (you wouldn't get it)",
            "because ily <3",
            "because i hate you </3",
            "idk",
            "i don't know :sob:",
            "because yes ?",
            "because no ?",
            "because wtf",
            "because pnat would be ashamed :wilted_rose:",
            "just because.",
            "idk bro",
        ]
        await message.reply(random.choice(responses))
    elif check_message(message, REGEX_QUESTIONMARK):
        responses = [
            "yea",
            "no",
            "feur",
            "kys",
            "perchance",
            "fuck yes",
            "hell naw",
            "idk",
            "yesn't",
            "yeah ?",
            "no ?",
            "wtf",
            "pnat would be ashamed :wilted_rose:",
            "i don't think so",
            "maybe",
            "idk vro",
            "yes",
            "no",
            "yes",
            "no",
            "yes",
            "no",
        ]
        await message.reply(random.choice(seq=responses))
    elif check_message(message, REGEX_QUOI, match_type=MatchType.ALWAYS_CAN_DISABLE):
        await message.reply("feur")
    elif check_message(message, REGEX_FEUR, match_type=MatchType.ALWAYS_CAN_DISABLE):
        await message.reply("rouge")
    elif check_message(
        message, REGEX_QUOICOUBEH, match_type=MatchType.ALWAYS_CAN_DISABLE,
    ):
        await message.reply(
            "apagnan\n\nquoicoubeh quoicoubeh quoicoubeh quoicoubeh quoicoubeh quoicoubeh quoicoubeh coubeh coubeh",
        )
    elif check_message(message, match_type=MatchType.NAME):
        await message.reply("what")
    elif (
        message.guild
        and message.guild.approximate_member_count
        and random.randint(0, message.guild.approximate_member_count * 300) == 0
    ) and check_message(message, match_type=MatchType.ALWAYS_CAN_DISABLE):
        await message.reply("g")
    elif (
        message.guild
        and message.guild.approximate_member_count
        and random.randint(0, message.guild.approximate_member_count * 300) == 0
    ) and check_message(message, match_type=MatchType.ALWAYS_CAN_DISABLE):
        await message.reply("IS THAT A MOTHERFUCKING JOJO REFERENCE ?")
