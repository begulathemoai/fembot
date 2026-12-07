import discord

from ...utils import auth, globals, logger, storage


@globals.tree.command(name="delchain", description="removes a particular chain from your corpus")
@discord.app_commands.describe(
    channel="the channel associated to the chain that should get deleted",
)
@auth.auth(auth_level=auth.PermissionLevel.MEMBER)
async def delchain(
    interaction: discord.Interaction,
    channel: discord.TextChannel,
) -> None:
    if channel.id in storage.get_corpuses(interaction.user.id):
        storage.remove_corpus(channel_id=channel.id,user_id=interaction.user.id)
        await interaction.edit_original_response(
            content=f"<#{channel.id}> has been removed from your corpus",
        )
    else:
        await interaction.edit_original_response(content="this channel is not in your corpus")
