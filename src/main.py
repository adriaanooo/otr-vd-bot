import os
from dotenv import load_dotenv
import datetime
import asyncio
import discord
from discord import app_commands
from discord.ext import commands, tasks

from sheet_reader import *


load_dotenv()

TOKEN = os.getenv('DISCORD_TOKEN')
GUILDID = discord.Object(id=725485701411635210)
SHEET = connect_to_sheet('1hzS7VQsyYnxTaS062iN5p3LBpTRd7qUE0c6AZafEM5s')
SECTIONS = {
    "kpis": ("Current KPIs", get_kpis),
    "general": ("General Info", get_general_info),
    "sus": ("Suspension Info", get_sus_info),
}
TZ = datetime.timezone(datetime.timedelta(hours=-5))
VD_MEET_TIME = datetime.time(hour=16, minute=30, tzinfo=TZ)

class VDBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix='!', intents=discord.Intents.default())

    async def setup_hook(self):
        self.tree.copy_global_to(guild=GUILDID)
        await self.tree.sync(guild=GUILDID)
        meeting_reminder.start()


bot = VDBot()


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")


@bot.tree.command(name='f27info', description='Shows vehicle info from the sheet')
@app_commands.describe(info_type="Which info to show")
@app_commands.rename(info_type="type")
@app_commands.choices(info_type=[
    app_commands.Choice(name="KPIs", value="kpis"),
    app_commands.Choice(name="General", value="general"),
    app_commands.Choice(name="Suspension", value="sus"),
])
async def f27info(interaction: discord.Interaction, info_type: app_commands.Choice[str]):
    await interaction.response.defer()  # acknowledge within 3 seconds

    title, getter = SECTIONS[info_type.value]
    data = await asyncio.to_thread(getter, SHEET)  # run the slow sheet read off the event loop

    lines = "\n".join(f"{k}: {v}" for k, v in data.items())
    text = f"__**{title}:**__\n\n{lines}\n\n*If not accurate, update sheet ID*"

    await interaction.followup.send(text[:2000])  # Discord's message limit
    
    
@tasks.loop(time=VD_MEET_TIME)
async def meeting_reminder():
    channel = bot.get_channel(1573386362072080454)
    if channel:
        await channel.send("VD Meet in **30 minutes**.")

        
@meeting_reminder.before_loop
async def before_meeting_reminder():
    await bot.wait_until_ready()
        

bot.run(TOKEN)
