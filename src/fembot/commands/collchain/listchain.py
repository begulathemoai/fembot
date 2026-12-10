import discord

from fembot.utils import auth, globals, storage


@globals.tree.command(
    name="listchain", description="lists all chains you have in your corpus",
)
@auth.auth(auth_level=auth.PermissionLevel.MEMBER)
async def listchain(
    interaction: discord.Interaction,
) -> None:
    corps = storage.get_corpuses(interaction.user.id)
    outie = f"# Chains for <@{interaction.user.id}>\n"
    for i, j in corps.items():
        outie += f"<#{i}>: **{len(j.chain)}** characters\n"
    view = discord.ui.LayoutView()
    view.add_item(discord.ui.TextDisplay(outie))
    await interaction.edit_original_response(
        content="", view=view, allowed_mentions=globals.NO_MENTION,
    )
