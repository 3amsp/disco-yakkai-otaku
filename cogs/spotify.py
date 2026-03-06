import discord
from discord.ext import commands, tasks
import os
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
from datetime import datetime, timezone, timedelta, time

JST = timezone(timedelta(hours=9))

class SpotifyCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.music_channel_id = int(os.environ.get('MUSIC_CHANNEL_ID'))
        self.charts = {
            "Japan Top 50": "37i9dQZEVXbKXQ4mDTEBXq",
            "Japan Viral 50": "37i9dQZEVXbINTEnbFeb8d",
            "Global Top 50": "37i9dQZEVXbMDoHDwVN2tF"
        }
        
        # Spotifyの初期化をここで行う
        client_id = os.getenv('SPOTIFY_CLIENT_ID')
        client_secret = os.getenv('SPOTIFY_CLIENT_SECRET')
        self.sp = spotipy.Spotify(auth_manager=SpotifyClientCredentials(
            client_id=client_id, client_secret=client_secret
        ))
        self.spotify_task.start()

    def cog_unload(self):
        self.spotify_task.cancel()

    # 毎日12:00に実行する場合: @tasks.loop(time=time(hour=12, minute=0, tzinfo=JST))
    @tasks.loop(minutes=10) 
    async def spotify_task(self):
        channel = self.bot.get_channel(self.music_channel_id)
        if not channel: return
        
        embed = discord.Embed(title="🎵 本日のSpotifyチャート 第1位はこんな曲だった", color=discord.Color.green(), timestamp=datetime.now(JST))
        
        found_any = False
        for name, playlist_id in self.charts.items():
            try:
                # 修正ポイント：market='JP' を追加し、安定性の高い playlist_items を使用
                results = self.sp.playlist_items(
                    playlist_id, 
                    limit=1, 
                    market='JP', 
                    additional_types=['track']
                )
                
                if results['items'] and results['items'][0]['track']:
                    track = results['items'][0]['track']
                    t_name = track['name']
                    a_name = track['artists'][0]['name']
                    s_url = track['external_urls']['spotify']

                    embed.add_field(
                        name=name, 
                        value=f"**{t_name}** / {a_name}\n[Play that music louder]({s_url})", 
                        inline=False
                    )
                    found_any = True
            except Exception as e: 
                print(f"DEBUG: {name} 取得失敗。エラー詳細: {e}")
        
        if found_any:
            await channel.send(embed=embed)

async def setup(bot):
    await bot.add_cog(SpotifyCog(bot))