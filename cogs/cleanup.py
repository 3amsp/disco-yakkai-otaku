import discord
from discord.ext import commands
import os
import asyncio

class CleanupCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.target_channel_id = int(os.environ.get('TARGET_CHANNEL_ID'))
        self.log_channel_id = int(os.environ.get('LOG_CHANNEL_ID'))

    @commands.Cog.listener()
    async def on_message(self, message):
        # Bot自身のメッセージ、または対象チャンネル以外なら無視
        if message.author == self.bot.user or message.channel.id != self.target_channel_id: 
            return
            
        print(f"メッセージ検知: {message.author.name}。3時間後に処理します...")
        await asyncio.sleep(10800)
        
        try:
            log_channel = self.bot.get_channel(self.log_channel_id)
            if log_channel: 
                await log_channel.send(f"**{message.author.display_name}**: {message.content}")
            await message.delete()
            print(f"処理完了: {message.author.name} のメッセージを整理しました。")
        except Exception as e: 
            print(f"整理エラー: {e}")

async def setup(bot):
    await bot.add_cog(CleanupCog(bot))