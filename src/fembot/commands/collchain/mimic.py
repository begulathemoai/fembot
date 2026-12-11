import enum

import discord
import markovify

from fembot.utils import auth, globals, storage


class Restriction(enum.Enum):
    server = 0
    channel = 1
    id = 2
    all = 3


@globals.tree.command(name="mimic", description="mimics the user's writing")
@discord.app_commands.describe(
    target="the user to mimic",
    restriction="which messages should be used",
    id="the id of the channel(s) to be used, separated by colons",
    extra_target="another user to mimic",
    extra_extra_target="another user to mimic",
)
@auth.auth(auth_level=auth.PermissionLevel.MEMBER)
async def mimic(
    interaction: discord.Interaction,
    target: discord.Member | None,
    extra_target: discord.Member | None,
    extra_extra_target: discord.Member | None,
    id: str | None,
    restriction: Restriction = Restriction.server,
) -> None:
    userid = target.id if target is not None else interaction.user.id
    if userid != interaction.user.id and restriction.name == "all":
        restriction = Restriction.server
    corps = storage.get_corpuses(userid)
    if extra_target:
        corps.update(storage.get_corpuses(extra_target.id))
    if extra_extra_target:
        corps.update(storage.get_corpuses(extra_extra_target.id))
    fc = []
    for cid, corp in corps.items():
        if (restriction.name == "id" and id is not None and str(cid) in id) or (
            restriction.name == "channel" and cid == interaction.channel_id
        ):
            fc.append(markovify.NewlineText(corp.chain))
        elif restriction.name == "server" and interaction.guild is not None:
            g = interaction.guild
            for ic in g.channels:
                if ic.id == cid:
                    fc.append(markovify.NewlineText(corp.chain))  # ruff: ignore[manual-list-comprehension]
        elif restriction.name == "all":
            fc.append(markovify.NewlineText(corp.chain))
    if len(fc) == 0:
        await interaction.edit_original_response(
            content="please collect some chains first and/or reduce your restriction level",
        )
        return
    model = markovify.combine(fc)
    tries = 0
    outie = ""
    while len(outie) < 300 and tries < 10:
        tries += 1
        outie += model.make_sentence(tries=100) + "..."
    if outie is None or outie == "":
        await interaction.edit_original_response(content=".....yeah i got nothing")
    else:
        embed = discord.Embed(
            title=f"{target.name + ' sounds' if target is not None else 'you sound'} like..."
            if not (extra_target or extra_extra_target)
            else "y'all sound like...",
            description=outie,
        )
        await interaction.edit_original_response(
            content="", embed=embed, allowed_mentions=globals.NO_MENTION,
        )
