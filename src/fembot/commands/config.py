from typing import Self

import discord

from ..utils import auth, globals





class ConfigView(discord.ui.LayoutView):
    """Customized LayoutView."""

    original_caller_id: int = 0
    select: discord.ui.Select

    async def interaction_check(
        self, interaction: discord.Interaction[discord.Client]
    ) -> bool:
        return interaction.user.id == self.original_caller_id

    def __init__(self, interaction: discord.Interaction) -> None:
        super().__init__()
        self.original_caller_id = interaction.user.id
        self.select = discord.ui.Select(
            options=[
                discord.SelectOption(
                    label="i'm so hi",
                    value="hi",
                    description="scientists reveal the",
                )
            ],
            placeholder="select config page",
        )
        
        self.add_item(
            discord.ui.Container(
                discord.ui.TextDisplay(
                    "Hai\nWelcome to fembot's configuration interface."
                ),
                discord.ui.Separator(),
                discord.ui.ActionRow(),
            )
        )

        async def callback(
            self: discord.ui.LayoutView,
            interaction: discord.Interaction,
            select: discord.ui.Select,
        ) -> None:
            print(select.values)


@globals.tree.command(name="config")
@auth.auth(auth.PermissionLevel.ADMIN)
async def config(interaction: discord.Interaction) -> None:
    view = ConfigView(interaction)
    await interaction.edit_original_response(content="", view=view)
