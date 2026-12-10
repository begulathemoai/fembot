import discord

from ...utils import auth, globals, logger, storage


@globals.tree.command(name="collchain", description="collects message chains")
@discord.app_commands.describe(target="the user whose chain should be collected", channel="the channel in which that chain should be collected")
@auth.auth(auth_level=auth.PermissionLevel.MEMBER)
async def collchain(interaction: discord.Interaction, target: discord.Member|None, channel: discord.TextChannel|None) -> None:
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
    await interaction.edit_original_response(
        content=f"now collecting chain for {tgt.name} in <#{ch.id}> :thumbsup:"
    )
    logger.log(f"now collecting messages for user {tgt.name} in <#{ch.id}>.")
    corpus: list[str] = [
        message.content
        async for message in ch.history(limit=None)
        if message.author == tgt
    ]
    logger.log(
        string=f"now done collecting messages for user {tgt.name} in <#{ch.id}>. corpus length is {str(len(corpus))}.",
    )
    if not interaction.is_expired():
        await interaction.edit_original_response(
            content=f"done collecting messages for <@{tgt.id}> in <#{ch.id}>. corpus length is {len(corpus)}.",
        )
    woaw = "\n".join(corpus)
    storage.add_or_update_corpus(storage.Corpus(woaw, tgt.id, ch.id))
