import discord

from ...utils import auth, globals


@globals.tree.command(name="pause", description="Pauses playback.")
@discord.app_commands.describe()
@auth.auth()
async def play(interaction: discord.Interaction) -> None:
    if (
        interaction.user.voice == None
        or type(interaction.user.voice.channel) != discord.VoiceChannel
    ):
        await interaction.edit_original_response(
            content="You're not in a voice channel."
        )
        return
    if not globals.guilds[
        interaction.guild_id
    ].playback_manager.voice_client.is_playing():
        await interaction.edit_original_response(
            content="Nothing is currently playing."
        )
        return
    globals.guilds[interaction.guild_id].playback_manager.voice_client.pause()
    await interaction.edit_original_response(content="Playback paused.")
