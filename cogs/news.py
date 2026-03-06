import discord
from discord.ext import commands, tasks
import os
import feedparser
from datetime import datetime, timezone, timedelta, time

JST = timezone(timedelta(hours=9))

class NewsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.news_channel_id = int(os.environ.get('NEWS_CHANNEL_ID'))
        self.sent_links = [] # グローバル変数をクラス内に移動
        self.rss_urls = {
            "総合トレンド": "https://news.google.com/rss?hl=ja&gl=JP&ceid=JP:ja",
            "エンタメ": "https://news.google.com/rss/headlines/section/topic/ENTERTAINMENT?hl=ja&gl=JP&ceid=JP:ja"
        }
        # 毎時0分の実行スケジュール（リスト）
        self.execution_times = [time(hour=h, minute=0, tzinfo=JST) for h in range(24)]
        self.news_task.start()

    def cog_unload(self):
        self.news_task.cancel()

    async def fetch_and_send_news(self, channel, category_name, url, color):
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries:
                if entry.link not in self.sent_links:
                    self.sent_links.append(entry.link)
                    if len(self.sent_links) > 100: self.sent_links.pop(0)
                    
                    embed = discord.Embed(
                        title=entry.title, url=entry.link,
                        description=f"{category_name}のここ1時間で話題のニュースです。どう思いました？",
                        color=color, timestamp=datetime.now(JST)
                    )
                    embed.set_author(name=f"トレンドのニュース - {category_name}", icon_url="https://pbs.twimg.com/profile_images/1926525110854275072/lh20GTJq_normal.jpg")
                    await channel.send(embed=embed)
                    break
        except Exception as e:
            print(f"ニュースエラー: {e}")

    @tasks.loop(time=[time(hour=h, minute=0, tzinfo=timezone(timedelta(hours=9))) for h in range(24)])
    async def news_task(self):
        now_hour = datetime.now(JST).hour
        if not (6 <= now_hour <= 23): return
        
        channel = self.bot.get_channel(self.news_channel_id)
        if not channel: return
        
        await self.fetch_and_send_news(channel, "総合トレンド", self.rss_urls["総合トレンド"], discord.Color.blue())
        await self.fetch_and_send_news(channel, "エンタメ", self.rss_urls["エンタメ"], discord.Color.red())

async def setup(bot):
    await bot.add_cog(NewsCog(bot))