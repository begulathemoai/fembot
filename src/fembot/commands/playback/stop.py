import discord

from ...utils import auth, globals


@globals.tree.command(name="stop", description="Stops playback and clears the queue.")
@discord.app_commands.describe()
@auth.auth()
async def stop(interaction: discord.Interaction) -> None:
    if not globals.guilds[
        interaction.guild_id
    ].playback_manager.voice_client.is_connected():
        await interaction.edit_original_response(
            content="the bot isn't even connected :wilted_rose:"
        )
    await globals.guilds[interaction.guild_id].playback_manager.stop()

    await interaction.edit_original_response(
        content="Playback stopped and queue cleared."
    )
