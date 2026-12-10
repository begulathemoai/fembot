import discord

from fembot.utils import exceptions, globals, storage

from . import downloader


class AttachmentDownloader(downloader.Downloader):
    guild: discord.Guild
    attachment: discord.Attachment

    def __init__(self, guild: discord.Guild, attachment: discord.Attachment) -> None:
        self.guild = guild
        self.attachment = attachment

    async def download(self) -> str:
        if self.attachment.size > globals.individual_song_size_limit:
            msg = f"The file was of size {self.attachment.size} while the maximum for this instance of fembot is {globals.individual_song_size_limit}."
            raise exceptions.FileTooBigError(
                msg,
            )
        filename = globals.guilds[self.guild.id].playback_manager.gen_and_reserve_uid()
        await self.attachment.save(
            storage.get_playback_storage_path(self.guild.id) + "/" + filename,
        )
        return filename
