from discord.ext import commands, tasks

import time

from util.const import *
from util.msgutil import *
from feeds.supportedfeeds import anyfeed
from util.loghelper import log_cog_load, log
from util.telegramhelper import telegram_send
from util.whook import threadhook_send


class RSSCog(commands.Cog, group_name="rss"):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.rss_parse_all.start()
        log_cog_load(self)


    @tasks.loop(hours=1)
    async def rss_parse_all(self):
        log.info("Parsing rss feeds")
        
        before = time.time()
        after = conf["last_sync"]

        try:
            for feed_url, hooks in conf["rss"].items():
                # fetch feed and posts
                feed = anyfeed(feed_url)
                if not feed:
                    continue
                feed.fetch_new_entries(after, before)
                posts = feed.get_posts()
                
                if not posts:
                    continue

                feed_json = load_json(hooks["json"], default=[])
                for post in posts:
                    post.fetch()
                    # json
                    # TODO test
                    # feed_json.insert(0, post.to_dict())

                    # telegram
                    for chat_id in hooks["tg"]:
                        try:
                            await telegram_send(chat_id, post)
                        except Exception as e:
                            log.error(f"Error sending to telegram: {e}")
                    
                    # discord
                    for channel_id in hooks["dc"]:
                        try:
                            channel = self.bot.get_channel(channel_id)
                            await threadhook_send(channel, self.bot, post.get_message(), post.get_username(), post.get_avatar())
                        except Exception as e:
                            log.error(f"Error sending to discord: {e}")
                
                if len(feed_json) > 128:
                    feed_json = feed_json[:128]
                save_json(hooks["json"], feed_json)

        except Exception as e:
            log.error(f"Error parsing feeds: {e}")
                
        conf["last_sync"] = before
        log.info(f"Parsed rss feeds in {time.time() - before:.2f}s")
        save_conf()


    @rss_parse_all.before_loop
    async def _before_loop(self):
        await self.bot.wait_until_ready()

        
async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(RSSCog(bot))