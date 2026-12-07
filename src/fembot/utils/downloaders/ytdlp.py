import discord
import yt_dlp

from . import downloader


class YtDlpDownloader(downloader.Downloader):
    def __init__(self, guild: discord.Guild, url: str) -> None:

        ydl_opts = {}
        ydl = yt_dlp.YoutubeDL(ydl_opts)  # pyright: ignore[reportArgumentType]
        info = ydl.extract_info(url, download=False)
        print(info)
