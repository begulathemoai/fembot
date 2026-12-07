import discord

from ...utils import auth, globals


@globals.tree.command(name="play", description="Plays a track from the queue.")
@discord.app_commands.describe(
    rank="The position in the queue of the track you want to play."
)
@auth.auth()
async def play(interaction: discord.Interaction, rank: int = 1) -> None:
    if (
        interaction.user.voice == None
        or type(interaction.user.voice.channel) != discord.VoiceChannel
    ):
        await interaction.edit_original_response(
            content="You're not in a voice channel."
        )
        return
    if (
        not globals.guilds[
            interaction.guild_id
        ].playback_manager.is_ready_for_playback()
        or globals.guilds[interaction.guild_id].playback_manager.voice_client.channel
        != interaction.user.voice.channel
    ):
        await globals.guilds[interaction.guild_id].playback_manager.connect(
            interaction.user.voice.channel
        )
        await interaction.edit_original_response(
            content="Connecting to the voice channel..."
        )
    elif (
        rank == 1
        and globals.guilds[
            interaction.guild_id
        ].playback_manager.voice_client.is_paused()
    ):
        globals.guilds[interaction.guild_id].playback_manager.voice_client.resume()
        await interaction.edit_original_response(content="Resuming music...")
        return
    for i in globals.guilds[interaction.guild_id].playback_manager.playlist:
        if (
            globals.guilds[interaction.guild_id].playback_manager.playlist[i].rank
            == rank
        ):
            globals.guilds[interaction.guild_id].playback_manager.play(i)
            await interaction.edit_original_response(
                content=f"Now playing `{globals.guilds[interaction.guild_id].playback_manager.playlist[i].pretty_name}`..."
            )
            return

    await interaction.edit_original_response(
        content=f"There's no track at rank {rank}. Use `/queue` to add one !"
    )
