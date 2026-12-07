import discord

from ...utils import auth, globals


@globals.tree.command(
    name="edit-setting", description="Edits fembot's settings for this server."
)
@discord.app_commands.describe(
    pc_category="The category in which personal channels should be created. [choose]",
    personal_channels_enabled="Whether the personal channel system should be enabled. [0=N,1=Y,2=noop]",
    no_ping_replies_enabled="Whether fembot should reply when you address it. [0=N,1=Y,2=noop]",
    unprompted_replies_enabled="Whether fembot should reply to messages that don't address it. [0=N,1=Y,2=noop]",
    le_kirk="charlie krik",
)
@auth.auth(auth_level=auth.PermissionLevel.ADMIN)
async def edit_setting(
    interaction: discord.Interaction,
    pc_category: discord.CategoryChannel = None,
    personal_channels_enabled: int = 2,
    no_ping_replies_enabled: int = 2,
    unprompted_replies_enabled: int = 2,
    le_kirk: int = 2,
):
    out = ""
    if pc_category != None:
        globals.guilds[
            interaction.guild_id
        ].new_personal_channel_category_id = pc_category.id
        out += "**OK** - Setting `pccategory` modified for this server.\n"
        out += f"=> the category in which personal channels will be created has been defined to <#{pc_category.id}>.\n"
    if personal_channels_enabled != 2:
        globals.guilds[interaction.guild_id].personal_channels_enabled = bool(
            personal_channels_enabled
        )
        out += (
            "**OK** - Setting `personal_channels_enabled` modified for this server.\n"
        )
        if bool(personal_channels_enabled):
            out += "=> the personal channel creation and editing commands are now accessible on this server\n"
        else:
            out += "=> the personal channel creation and editing commands are now inaccessible on this server\n"
    if no_ping_replies_enabled != 2:
        globals.guilds[interaction.guild_id].no_ping_replies_enabled = bool(
            no_ping_replies_enabled
        )
        out += "**OK** - Setting `no_ping_replies_enabled` modified for this server.\n"
        if bool(no_ping_replies_enabled):
            out += "=> fembot will reply if addressed directly\n"
        else:
            out += "=> fembot won't reply even when addressed directly\n"
    if unprompted_replies_enabled != 2:
        globals.guilds[interaction.guild_id].unprompted_no_ping_replies_enabled = bool(
            unprompted_replies_enabled
        )
        out += (
            "**OK** - Setting `unprompted_replies_enabled` modified for this server.\n"
        )
        if bool(unprompted_replies_enabled):
            out += '=> fembot will reply to some messages by itself (like "kirk" or "yuri")\n'
        else:
            out += "=> fembot will only reply if you directly call it\n"
    if le_kirk != 2:
        globals.guilds[interaction.guild_id].enable_the_kirk = bool(le_kirk)
        out += "**OK** - Setting `le_kirk` modified for this server.\n"
        if bool(le_kirk):
            out += '=> fembot will reply with copypastas to all messages containing "kirk" and will accept kirk commands.\n'
        else:
            out += '=> fembot will not reply to messages containing "kirk" and won\'t accept kirk commands.\n'
    if out == "":
        out = "**ERROR** - No setting was changed"
    else:
        globals.guilds[interaction.guild_id].update_storage()

    await interaction.edit_original_response(content=out)
