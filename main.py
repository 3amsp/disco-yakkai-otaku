import discord
from discord.ext import commands
import os
from dotenv import load_dotenv

load_dotenv()

# Intentsの設定
intents = discord.Intents.default()
intents.message_content = True 

# ClientではなくBotを使用します
bot = commands.Bot(command_prefix='!', intents=intents)

# 読み込む機能（Cogs）のリスト
INITIAL_EXTENSIONS = [
    'cogs.news',
    'cogs.blog',
#    'cogs.spotify',
    'cogs.cleanup'
]

@bot.event
async def on_ready():
    print(f'統合BOT起動成功: {bot.user}')
    # Cogsを順番に読み込む
    for extension in INITIAL_EXTENSIONS:
        try:
            await bot.load_extension(extension)
            print(f'✅ {extension} を読み込みました')
        except Exception as e:
            print(f'❌ {extension} の読み込みに失敗: {e}')

if __name__ == '__main__':
    TOKEN = os.environ.get('DISCORD_BOT_TOKEN')
    bot.run(TOKEN)