import discord
from discord.ext import commands, tasks
import os
import feedparser
#
class BlogCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.music_channel_id = int(os.environ.get('MUSIC_CHANNEL_ID'))
        self.blog_url = "https://rssblog.ameba.jp/angerme-new/theme-10118535707.xml"
        self.sent_links = []
        self.blog_task.start()

    def cog_unload(self):
        self.blog_task.cancel()

    @tasks.loop(minutes=10)
    async def blog_task(self):
        channel = self.bot.get_channel(self.music_channel_id)
        if not channel: return
        try:
            feed = feedparser.parse(self.blog_url)
            if feed.entries and feed.entries[0].link not in self.sent_links:
                entry = feed.entries[0]
                self.sent_links.append(entry.link)
                await channel.send(f"🌟 **後藤花さんがブログを更新しました**\n\n{entry.title}\n{entry.link}")
        except Exception as e: 
            print(f"ブログエラー: {e}")

async def setup(bot):
    await bot.add_cog(BlogCog(bot))