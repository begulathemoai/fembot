import discord

from fembot.utils import auth, globals


@globals.tree.command(
    name="edit-setting", description="Edits fembot's settings for this server."
)
@discord.app_commands.describe(
    pc_category="The category in which personal channels should be created.",
    personal_channels_enabled="Whether the personal channel system should be enabled.",
    no_ping_replies_enabled="Whether fembot should reply when you address it.",
    unprompted_replies_enabled="Whether fembot should reply to messages that don't address it.",
    le_kirk="charlie krik",
)
@auth.auth(auth_level=auth.PermissionLevel.ADMIN)
async def edit_setting(
    interaction: discord.Interaction,
    *,
    pc_category: discord.CategoryChannel | None,
    personal_channels_enabled: bool | None,
    no_ping_replies_enabled: bool | None,
    unprompted_replies_enabled: bool | None,
    le_kirk: bool | None,
) -> None:
    if interaction.guild_id is None:
        await interaction.edit_original_response(
            content="Cannot access guild settings."
        )
        return
    out = ""
    if pc_category is not None:
        globals.guilds[
            interaction.guild_id
        ].new_personal_channel_category_id = pc_category.id
        out += "**OK** - Setting `pccategory` modified for this server.\n"
        out += f"=> the category in which personal channels will be created has been defined to <#{pc_category.id}>.\n"
    if personal_channels_enabled is not None:
        globals.guilds[
            interaction.guild_id
        ].personal_channels_enabled = personal_channels_enabled

        out += (
            "**OK** - Setting `personal_channels_enabled` modified for this server.\n"
        )
        if personal_channels_enabled:
            out += "=> the personal channel creation and editing commands are now accessible on this server\n"
        else:
            out += "=> the personal channel creation and editing commands are now inaccessible on this server\n"
    if no_ping_replies_enabled is not None:
        globals.guilds[
            interaction.guild_id
        ].no_ping_replies_enabled = no_ping_replies_enabled
        out += "**OK** - Setting `no_ping_replies_enabled` modified for this server.\n"
        if no_ping_replies_enabled:
            out += "=> fembot will reply if addressed directly\n"
        else:
            out += "=> fembot won't reply even when addressed directly\n"
    if unprompted_replies_enabled is not None:
        globals.guilds[
            interaction.guild_id
        ].unprompted_no_ping_replies_enabled = unprompted_replies_enabled
        out += (
            "**OK** - Setting `unprompted_replies_enabled` modified for this server.\n"
        )
        if unprompted_replies_enabled:
            out += '=> fembot will reply to some messages by itself (like "kirk" or "yuri")\n'
        else:
            out += "=> fembot will only reply if you directly call it\n"
    if le_kirk is not None:
        globals.guilds[interaction.guild_id].enable_the_kirk = le_kirk
        out += "**OK** - Setting `le_kirk` modified for this server.\n"
        if le_kirk:
            out += '=> fembot will reply with copypastas to all messages containing "kirk" and will accept kirk commands.\n'
        else:
            out += '=> fembot will not reply to messages containing "kirk" and won\'t accept kirk commands.\n'
    if not out:
        out = "**ERROR** - No setting was changed"
    else:
        globals.guilds[interaction.guild_id].update_storage()

    await interaction.edit_original_response(content=out)
