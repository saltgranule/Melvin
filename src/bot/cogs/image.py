import io
import re
import logging
import discord
from discord import app_commands
from discord.ext import commands

from bot.ui import ResponseUI, send_error
from core.helpers import images
from core.module_registry import Module

log = logging.getLogger(__name__)

KEY = "image"

MODULE = Module(
    KEY,
    "Image",
    "Turn images into gifs, captions, stickers and emoji.",
)

MAX_INPUT = 25 * 1024 * 1024
EMOJI_NAME = re.compile(r"^[a-zA-Z0-9_]{2,32}$")
MENU_SCOPE = {
    "allowed_installs": app_commands.AppInstallationType(guild=True, user=True),
    "allowed_contexts": app_commands.AppCommandContext(guild=True, dm_channel=True, private_channel=True),
}

async def read_image(attatchment: discord.Attachment) -> bytes:
    if attatchment.size > MAX_INPUT:
        raise images.ImageError("file too large")
    if not (attatchment.content_type or "").startswith("image/"):
        raise images.ImageError("not an image")
    return await attatchment.read()


def first_image(message: discord.Message) -> discord.Attachment | None:
    for attachment in message.attachments:
        if (attachment.content_type or "").startswith("image/"):
            return attachment
    return None


class CaptionModal(discord.ui.Modal, title="caption"):
    def __init__(self, cog: "ImageCog", image: discord.Attachment) -> None:
        super().__init__()
        self.cog = cog
        self.image = image
        self._text_input = discord.ui.TextInput(placeholder="caption goes here", min_length=1, max_length=200)
        self.add_item(discord.ui.Label(text="enter a caption.", component=self._text_input))
        self._gif_input = discord.ui.Checkbox(default=True)
        self.add_item(discord.ui.Label(text="send as gif", component=self._gif_input))

    async def on_submit(self, interaction: discord.Interaction) -> None:
        await self.cog.caption.callback(self.cog, interaction, self.image, self._text_input.value, self._gif_input.value)


@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
class ImageCog(commands.GroupCog, name=KEY, description="turn images into gifs, captions, stickers and emoji.",):
    def __init__(self, bot: commands.Bot) -> None:
        super().__init__()
        self.bot = bot
        self.menus = (app_commands.ContextMenu(name="convert to gif", callback=self.gif_message, **MENU_SCOPE), app_commands.ContextMenu(name="add caption", callback=self.caption_message, **MENU_SCOPE))

    async def cog_load(self) -> None:
        for menu in self.menus:
            self.bot.tree.add_command(menu)

    async def cog_unload(self) -> None:
        for menu in self.menus:
            self.bot.tree.remove_command(menu.name, type=menu.type)

    async def gif_message(self, interaction: discord.Interaction, message: discord.Message) -> None:
        image = first_image(message)
        if image is None:
            await send_error(interaction, "that message has no image attached.")
            return
        await self.gif.callback(self, interaction, image)

    async def caption_message(self, interaction: discord.Interaction, message: discord.Message) -> None:
        image = first_image(message)
        if image is None:
            await send_error(interaction, "no image/gif attached, probably because klipy has this as an MP4")
            return
        await interaction.response.send_modal(CaptionModal(self, image))

    @app_commands.command(name="gif", description="convert an image to a gif.")
    async def gif(self, interaction: discord.Interaction, image: discord.Attachment) -> None:
        await interaction.response.defer()
        data = await images.to_gif(await read_image(image))
        await interaction.followup.send(file=discord.File(io.BytesIO(data),"image.gif"))

    @app_commands.command(name="caption", description="add a caption above an image.")
    @app_commands.describe(togif="send the result as a gif.")
    async def caption(self, interaction: discord.Interaction, image: discord.Attachment, text: app_commands.Range[str, 1, 200], togif: bool = False) -> None:
        await interaction.response.defer()
        data, ext = await images.caption(await read_image(image),text)
        if togif and ext != "gif":
            data, ext = await images.to_gif(data), "gif"
        await interaction.followup.send(file=discord.File(io.BytesIO(data),f"caption.{ext}"))

    @app_commands.command(name="emoji", description="add an image as a server emoji.")
    @app_commands.checks.has_permissions(manage_expressions=True)
    @app_commands.checks.bot_has_permissions(manage_expressions=True)
    async def emoji(self, interaction: discord.Interaction, image: discord.Attachment, name: app_commands.Range[str, 2, 32]) -> None:
        if not interaction.is_guild_integration():
            await send_error(interaction, "this only works in a server melvin is in.")
            return
        if not EMOJI_NAME.match(name):
            await send_error(interaction, "emoji names can only use letters, numbers and underscores.")
            return
        await interaction.response.defer()
        data, ext = await images.to_emoji(await read_image(image))
        guild = interaction.guild
        animated = ext == "gif"
        if sum(e.animated == animated for e in guild.emojis) >= guild.emoji_limit:
            await send_error(interaction, f"this server has no free {'animated' if animated else 'static'} emoji slots.")
            return
        try:
            emoji = await guild.create_custom_emoji(name=name, image=data, reason=f"added by {interaction.user}")
        except discord.HTTPException as e:
            await send_error(interaction, f"discord rejected that emoji because {e.text}")
            return
        await interaction.followup.send(view=ResponseUI(f"added {emoji} as :{emoji.name}:"))

    @app_commands.command(name="sticker", description="add an image as a server sticker.")
    @app_commands.checks.has_permissions(manage_expressions=True)
    @app_commands.checks.bot_has_permissions(manage_expressions=True)
    @app_commands.describe(emoji="a unicode emoji that matches the sticker.")
    async def sticker(self, interaction: discord.Interaction, image: discord.Attachment, name: app_commands.Range[str, 2, 30], emoji: str) -> None:
        if not interaction.is_guild_integration():
            await send_error(interaction, "this only works in a server melvin is in.")
            return
        await interaction.response.defer()
        data, ext = await images.to_sticker(await read_image(image))
        guild = interaction.guild
        if len(guild.stickers) >= guild.sticker_limit:
            await send_error(interaction, "this server has no free sticker slots.")
            return
        try:
            await guild.create_sticker(name=name, description="", emoji=emoji.strip(), file=discord.File(io.BytesIO(data), f"sticker.{ext}"), reason=f"added by {interaction.user}")
        except discord.HTTPException as e:
            await send_error(interaction, f"discord rejected that sticker because {e.text}")
            return
        await interaction.followup.send(view=ResponseUI(f"added the {name} sticker."))


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(ImageCog(bot))
