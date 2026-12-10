import datetime as dt

import discord

from fembot.utils import auth, globals, logger, storage


@globals.tree.command(name="collchain", description="collects message chains")
@discord.app_commands.describe(
    target="the user whose chain should be collected",
    channel="the channel in which that chain should be collected",
)
@auth.auth(auth_level=auth.PermissionLevel.MEMBER)
async def collchain(
    interaction: discord.Interaction,
    target: discord.Member | None,
    channel: discord.TextChannel | None,
) -> None:
    if type(interaction.user) is discord.User:
        await interaction.edit_original_response(
            content="i can't collect a chain here",
        )
        return
    tgt: discord.Member = target if target is not None else interaction.user  # ty: ignore[invalid-assignment]
    ch = channel if channel is not None else interaction.channel
    if type(ch) is not discord.TextChannel:
        await interaction.edit_original_response(
            content="i can't collect a chain here",
        )
        return
    corps = storage.get_corpuses(tgt.id)

    timestamp: int = 1420070401  # discord epoch
    oldchain: str = ""
    if ch.id in corps:
        timestamp = corps[ch.id].last_update
        oldchain = corps[ch.id].chain
    await interaction.edit_original_response(
        content=f"now collecting chain for {tgt.name} in <#{ch.id}> :thumbsup:"
        + (
            f"\nlast collection was on <t:{timestamp}:D>"
            if timestamp != 1420070401
            else ""
        ),
    )
    logger.log(f"now collecting messages for user {tgt.name} in <#{ch.id}>.")
    corpus: list[str] = [
        message.content
        async for message in ch.history(
            limit=None,
            after=dt.datetime.fromtimestamp(timestamp),
        )
        if message.author == tgt and message.content
    ]
    logger.log(
        string=f"now done collecting messages for user {tgt.name} in <#{ch.id}>. corpus length is {len(corpus)!s}.",
    )
    if not interaction.is_expired():
        await interaction.edit_original_response(
            content=f"done collecting messages for <@{tgt.id}> in <#{ch.id}>. corpus length is {len(corpus)}."
            + (
                f"\nlast collection was on <t:{timestamp}:D>"
                if timestamp != 1420070401
                else ""
            ),
        )
    newchain = "\n".join(corpus)
    if oldchain:
        newchain = oldchain + "\n" + newchain
    storage.add_or_update_corpus(storage.Corpus(newchain, tgt.id, ch.id))
