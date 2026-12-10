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
GUILDIDS = [discord.Object(id=725485701411635210), discord.Object(id=1573385664676757795)]
SHEET = connect_to_sheet('SHEET_ID')
SECTIONS = {
    "kpis": ("Current KPIs", get_kpis),
    "general": ("General Info", get_general_info),
    "sus": ("Suspension Info", get_sus_info),
}

# Hopefully this works
TZ = datetime.timezone(datetime.timedelta(hours=-5))
VD_MEET_TIME = datetime.time(hour=16, minute=30, tzinfo=TZ)
VD_MEET_DAY = 6

class VDBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix='!', intents=discord.Intents.default())

# This is a setup function that runs when Discord starts the bot
    async def setup_hook(self):
        
        # Allows slash commands
        for guildid in GUILDIDS:
            self.tree.copy_global_to(guild=guildid)
            await self.tree.sync(guild=guildid)

        meeting_reminder.start()


bot = VDBot()


# Prints bot user ID and username in host terminal when connected and ready
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")

# This chunk of code is for the 'f27info' slash command
# It basically runs a getter function based on the selected info type
@bot.tree.command(name='f27info', description='Shows vehicle info from the sheet')
@app_commands.describe(info_type="Which info to show")
@app_commands.rename(info_type="type")
@app_commands.choices(info_type=[
    app_commands.Choice(name="KPIs", value="kpis"),
    app_commands.Choice(name="General", value="general"),
    app_commands.Choice(name="Suspension", value="sus"),
])
async def f27info(interaction: discord.Interaction, info_type: app_commands.Choice[str]):
    # Tells Discord a slash command was recieved
    await interaction.response.defer()

    # The to thread function prevents Discord from timing out while the getter function reads the
    # sheet
    title, getter = SECTIONS[info_type.value]
    data = await asyncio.to_thread(getter, SHEET)

    lines = "\n".join(f"{k}: {v}" for k, v in data.items())
    text = f"__**{title}:**__\n\n{lines}\n\n*If not accurate, update sheet ID*"

    # If the text exceeds Discord's message limit, it splits into 2 messages
    await interaction.followup.send(text[:2000])
    
    
# A looping task for the VD meeting time reminder
@tasks.loop(time=VD_MEET_TIME)
async def meeting_reminder():
    channel = bot.get_channel(1573386362072080454)
    if channel and datetime.datetime.now(TZ).weekday() == VD_MEET_DAY:
        await channel.send("<@1574080876734578788> VD Meet in **30 minutes**. Please make sure your slides are updated.")

        
# Ensures the meeting reminder task doesn't start until it has connected to Discord
@meeting_reminder.before_loop
async def before_meeting_reminder():
    await bot.wait_until_ready()
        

bot.run(TOKEN)
