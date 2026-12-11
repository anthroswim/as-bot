import os
import discord
from discord import app_commands
from discord.ext import commands

from posts.supported import anypost
from util.loghelper import log_cog_load, log
from util.msgutil import devcheck
from util.whook import threadhook_send

class RedditCog(commands.GroupCog, group_name="debug"):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        log_cog_load(self)

    @app_commands.command(name="embed", description="embed a poast for debugging")
    async def embed_post(self, interaction: discord.Interaction, link: str):
        if not await devcheck(interaction):
            return
        await interaction.response.defer(ephemeral=True)
        try:
            post = anypost(link.split(" ")[0])
            if post is None:
                raise Exception(f"Unsupported post")
            
            await post.fetch()
            await threadhook_send(interaction.channel, self.bot, post.get_message(), post.get_username(), post.get_avatar())
            
            await interaction.followup.send("Done", ephemeral=True)
        except Exception as e:
            log.error(e)
            await interaction.followup.send(f"Failed to embed: `{e}`", ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(RedditCog(bot))