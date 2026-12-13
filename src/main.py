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
SHEET = connect_to_sheet(os.getenv('SHEET_ID'))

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
@bot.tree.command(name='f27info', description='Shows vehicle info from the sheet')
async def f27info(interaction: discord.Interaction):
    # Tells Discord a slash command was recieved
    await interaction.response.defer()

    # The to thread function prevents Discord from timing out while the getter function reads the
    # sheet
    general_items, kpi_items, sus_items = await asyncio.to_thread(get_info, SHEET)

    # Embeded message
    embed = discord.Embed(
        title="Up-to-Date Vehicle Specifications",
        description="Summary of general vehicle info, suspension info, and KPIs",
        url=os.getenv('SHEET_LINK'),
        color=discord.Color.orange(),
        timestamp=datetime.datetime.now(datetime.timezone.utc)
    )

    embed.set_author(
        name=interaction.user.display_name,
        icon_url=interaction.user.display_avatar.url
    )

    logo_img = discord.File('./OTRLogo.jpg', filename='OTRLogo.jpg')
    banner_img = discord.File('./F27WindTunnel.jpg', filename='F27WindTunnel.jpg')

    embed.set_thumbnail(url='attachment://OTRLogo.jpg')
    embed.set_image(url='attachment://F27WindTunnel.jpg')

    embed.add_field(
        name='General Info', value='General vehicle specs.', inline=False
    )

    for key, val in general_items.items():
        embed.add_field(
            name=key, value=val, inline=True
        )

    embed.add_field(
        name='Suspension Info', value='General suspension specs.', inline=False
    )

    for key, val in sus_items.items():
        embed.add_field(
            name=key, value=val, inline=True
        )

    embed.add_field(
        name='KPIs', value='Important vehicle balance and performance metrics.', inline=False
    )

    for key, val in kpi_items.items():
        embed.add_field(
            name=key, value=val, inline=True
        )

    await interaction.followup.send(embed=embed, files=[logo_img, banner_img])
    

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
