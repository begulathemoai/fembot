import io

import discord

from fembot.utils import auth, globals, storage


@globals.tree.command(
    name="exportchain",
    description="gets a chain from your corpus and sends it in the chat",
)
@discord.app_commands.describe(
    channel="the channel associated to the chain that should be exported",
)
@auth.auth(auth_level=auth.PermissionLevel.MEMBER)
async def exportchain(
    interaction: discord.Interaction,
    channel: discord.TextChannel,
) -> None:
    c = storage.get_corpuses(interaction.user.id)
    if channel.id in c:
        await interaction.edit_original_response(
            content=f"getting chain for <#{channel.id}>",
        )
        chain = io.BytesIO(initial_bytes=c[channel.id].chain.encode())

        await (await interaction.original_response()).reply(
            file=discord.File(fp=chain, filename="chain.txt"),
        )
    else:
        await interaction.edit_original_response(
            content="this channel is not in your corpus",
        )
