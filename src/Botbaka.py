import asyncio
import random
import sys
from zoneinfo import ZoneInfo
import discord
import os
import re
from discord.ext import tasks, commands
import json
from datetime import datetime, timedelta
from datetime import time
import calendar
from discord import Option
from dotenv import load_dotenv
from contextlib import closing
import sqlite3

ROLE_MESSAGE_FILE = 'rolemessage.json'
DB_PATH = 'data.db'

role_message_id = None

role_message = []
if os.path.isfile(ROLE_MESSAGE_FILE):
    with open(ROLE_MESSAGE_FILE, 'r') as file:
        try:
            role_json = json.load(file)
            role_message_id = role_json[0]['role_message_id']
        except:
            pass


load_dotenv(dotenv_path='.env')

DB_LOCK = asyncio.Lock()

# Servers
KEKSRUNDE = int(os.environ.get('KEKSRUNDE'))
BOT_HOEHLE = int(os.environ.get('BOTHOEHLE'))

# Channels
KEKSRUNDE_HAUPTCHAT = int(os.environ.get('KEKSRUNDE_HAUPTCHAT'))
BOTHOEHLE_CMD_CHANNEL = int(os.environ.get('BOTHOEHLE_CMD_CHANNEL'))
BOT_LOG_CHANNEL = int(os.environ.get('BOTLOG'))

# Roles
ADMIN_ROLE = int(os.environ.get("ADMIN_ROLE"))
BOTBAKA_ADMIN_ROLE = int(os.environ.get("BOTBAKA_ADMIN_ROLE"))

LOCAL_TZ = ZoneInfo("Europe/Berlin")

bot = commands.Bot(command_prefix="/", intents=discord.Intents.all())

roleList = {
    "💚": "Green",
    "🍪": "Keksritter",
    "🧟‍♂️": "7Tagesadventisten",
    "🤡": "four clowns walk into a bank ...",
    "⛏️": "Space Rock Junkies",
    "👻": "Phasmocrew",
    "🤖": "Robokiller",
    "👺": "Gamer Gremlins",
    "🏰": "Zivilisation 6",
    "📍": "geo Rätseler",
    "💣": "Gegenschlag 2",
    "<:catft:685124473476743215>": "Gunfire Reborn",
    "🦽": "Free-for-all",
    "🔫": "guntastbar",
    "<:baddragon:863485520721870898>": "bonk"
}

# For month validation
month_days = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

trefferzonen = ["linken Bein", "linken Bein", "linken Bein",
                "rechten Bein", "rechten Bein","rechten Bein",
                "Bauch", "Bauch",
                "linken Arm", "linken Arm", "linken Arm",
                "rechten Arm", "rechten Arm", "rechten Arm",
                "Oberkörper", "Oberkörper", "Oberkörper", "Oberkörper",
                "Kopf", "Kopf"]

salutes = ["Rock on!", "Rock! (burp) And! (burp) Stone! (burp)", "Stone and Rock! Oh, wait?", "For Teamwork!", "Rock and Stone! It never gets old.", "Let's Rock and Stone!",
           "Rock and Stone... Yeeaaahhh!", "", "ROCK! AND! STONE!", "Rock... Solid!", "Galaxy's finest!", "For those about to Rock and Stone, we salute you!",
           "Rock and Stone you beautiful dwarf!", "Rockitty Rock and Stone!", "Gimmie an R! Gimmie an S! Gimmie a Rock. And. Stone!", "We're the best!",
           "If I had a credit for every Rock and Stone.", "Rock and Stone like there's no tomorrow!", "Rock and Stone, the pretty sound of teamwork!", "Gimmie a Rock... and Stone!",
           "Rock me like a Stone!", "By the Beard!",  "Leave No Dwarf Behind!", "Rock solid!", "Rock and Stone, Brother!", "Rock and Stone to the Bone!", "Rock and Stone everyone!",
           "Come on guys! Rock and Stone!", "None can stand before us!", "Yeaahhh! Rock and Stone!", "Rock and Stone forever!", "Rock and Stone!", "For Rock and Stone!",
           "If you don't Rock and Stone, you ain't comin' home!", "Rock and Stone in the Heart!", "For Karl!", "Did I hear a Rock and Stone?", "We fight for Rock and Stone!",
           "We are unbreakable!", "Rock and roll!", "Rock and roll and stone!", "That's it lads! Rock and Stone!", "Like that! Rock and Stone!"]


async def log(log_message):
    timestamp = datetime.now(LOCAL_TZ)
    message = str(timestamp)+" - "+log_message+"\n\n"
    channel = bot.get_channel(BOT_LOG_CHANNEL)
    if channel is None:
        channel = await bot.fetch_channel(BOT_LOG_CHANNEL)
    
    await channel.send(message)


@bot.event
async def on_member_remove(member):
    guild = bot.get_guild(payload.guild_id)
    leaveMessage = payload.user.name+" just left the server "+guild.name
    await log(f"{member.name} just left the server {member.guild.name}")


@bot.event
async def on_raw_reaction_add(payload: discord.RawReactionActionEvent):
    if payload.user_id == bot.user.id:
        return  # Ignore bot's own reactions
    if payload.message_id != role_message_id:
        return  # Ignore other messages

    guild = bot.get_guild(payload.guild_id)
    member = payload.member
    emoji = str(payload.emoji)

    if emoji in roleList:
        role = discord.utils.get(guild.roles, name=roleList[emoji])
        if role:
            await member.add_roles(role)


@bot.event
async def on_raw_reaction_remove(payload: discord.RawReactionActionEvent):
    if payload.user_id == bot.user.id:
        return
    if payload.message_id != role_message_id:
        return

    guild = bot.get_guild(payload.guild_id)
    member = await guild.fetch_member(payload.user_id)
    emoji = str(payload.emoji)

    if emoji in roleList:
        role = discord.utils.get(guild.roles, name=roleList[emoji])
        if role:
            await member.remove_roles(role)


@bot.event
async def on_ready():
    await log('Bot started!')

    if not checkBirthday.is_running():
        checkBirthday.start()
    if not checkReminders.is_running():
       checkReminders.start()
    if not checkAlive.is_running():
        checkAlive.start()


@tasks.loop(time=time(hour=1, tzinfo=LOCAL_TZ), reconnect=True)
async def checkAlive():
    channel = bot.get_channel(BOT_LOG_CHANNEL)
    if channel is None:
        channel = await bot.fetch_channel(BOT_LOG_CHANNEL)
    
    await channel.send(str(datetime.now()) + " - I am alive.")


@tasks.loop(time=time(hour=0, minute=3, second=0, tzinfo=LOCAL_TZ), reconnect=True)
async def checkBirthday():
    today = datetime.now(LOCAL_TZ)
    day = today.day
    month = today.month
    # special handling for "LayDay"
    if day == 8 and month == 8:
        channel = bot.get_channel(KEKSRUNDE_HAUPTCHAT)
        if channel is None:
            channel = await bot.fetch_channel(KEKSRUNDE_HAUPTCHAT)
        await channel.send(f"Happy LayDay <@{int(os.environ.get('LAY'))}>!")
    async with DB_LOCK:
        with closing(sqlite3.connect(DB_PATH)) as conn:
            with conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT id, day, month FROM birthdays
                    WHERE day=? AND month=?
                """, (day, month))
                rows = cursor.fetchall()
    
    if not rows:
        return

    channel = bot.get_channel(KEKSRUNDE_HAUPTCHAT)
    if channel is None:
        channel = await bot.fetch_channel(KEKSRUNDE_HAUPTCHAT)
    for user_id, _, _ in rows:
        await channel.send(f"Happy Birthday <@{user_id}>!")


@tasks.loop(minutes=1, reconnect=True)
async def checkReminders():
    """Check the database for due reminders and send them."""
    now = datetime.now(LOCAL_TZ)
    async with DB_LOCK:
        with closing(sqlite3.connect(DB_PATH)) as conn:
            with conn:
                cursor = conn.cursor()
                cursor.execute("""SELECT id, user_id, channel_id, remind_at,
                message FROM reminders WHERE remind_at <= ?""", (now.isoformat(),))
                rows = cursor.fetchall()
    
    due_reminders = []
    for reminder_id, user_id, channel_id, remind_at_str, message in rows:
        remind_at = datetime.fromisoformat(remind_at_str)

        if remind_at <= now:
            channel = bot.get_channel(channel_id)
            if channel is None:
                channel = await bot.fetch_channel(channel_id)
            user = await bot.fetch_user(user_id)
            if channel and user:
                await channel.send(f"Reminder by {user.mention}: {message}")
                due_reminders.append(reminder_id)
    
    if due_reminders:
        async with DB_LOCK:
            with closing(sqlite3.connect(DB_PATH)) as conn:
                with conn:
                    cursor = conn.cursor()
                    cursor.executemany("DELETE FROM reminders WHERE id=?", [(reminder,) for reminder in due_reminders])


@bot.slash_command(guild_ids=[BOT_HOEHLE, KEKSRUNDE], description='Add your birthday as a reminder for your senile friends.')
async def add_birthday(
    ctx,
    day: Option(int, "Day"),  # type: ignore
    month: Option(int, "Month"),  # type: ignore
    user: Option(discord.User, "User (optional)", required=False)  # type: ignore
):
    if not isinstance(day, int) or not isinstance(month, int):
        await ctx.respond('Day and month must be numeric.', ephemeral=True)
        return

    if day == 69 or month == 69:
        await ctx.respond("Oh look, we got ourselves a comedian here.")
        return

    if 1 <= month <= 12:
        if not 1 <= day <= month_days[month]:
            await ctx.respond(calendar.month_name[month]+" doesn't have "+str(day)+" days.", ephemeral=True)
            return

        if user is None:
            user = ctx.author

        async with DB_LOCK:
            with closing(sqlite3.connect(DB_PATH)) as conn:
                with conn:
                    cur = conn.cursor()
                    # Check if user is already added
                    cur.execute("SELECT id FROM birthdays WHERE id=?", (str(user.id),))
                    existing = cur.fetchone()

                    if not existing:
                        cur.execute("INSERT INTO birthdays (id, day, month) VALUES (?, ?, ?)", (str(user.id), day, month))
            
        if existing:
            await ctx.respond(f"{user.name}'s birthday is already added.", ephemeral=True)
            return

        await ctx.respond("Birthday saved for "+user.name)

    else:
        await ctx.respond("Incorrect month value provided.", ephemeral=True)


@bot.slash_command(guild_ids=[BOT_HOEHLE, KEKSRUNDE], description='Add a reminder for yourself or others (assumes Western European Time!!)')
async def add_reminder(
    ctx,
    reminder_message: Option(str, "Your reminder message"), # type: ignore
    date: Option(str, "Date in format dd.mm.yyyy", required = False), # type: ignore
    time: Option(str, "Time in format hh:mm (German Time!)", required = False) # type: ignore
):
    try:
        if date is None and time is None:
            await ctx.respond("Either time or date must be set.", ephemeral=True)
            return

        date = date or datetime.now(LOCAL_TZ).strftime("%d.%m.%Y")
        time = time or datetime.now(LOCAL_TZ).strftime("%H:%M")

        combined_timestamp = f"{date} {time}"
        local_dt = datetime.strptime(combined_timestamp, "%d.%m.%Y %H:%M").replace(tzinfo=LOCAL_TZ)

        # If date is today's date and time is in the past -> set to tomorrow's time
        if (date == datetime.now(LOCAL_TZ).strftime("%d.%m.%Y")) and (local_dt <= datetime.now(LOCAL_TZ)):
            local_dt += timedelta(days=1)

        # Final check combined datetime is in the future
        elif local_dt <= datetime.now(LOCAL_TZ):
            await ctx.respond("The specified date and time must be in the future.", ephemeral=True)
            return

        async with DB_LOCK:
            with closing(sqlite3.connect(DB_PATH)) as conn:
                with conn:
                    cursor = conn.cursor()
                    cursor.execute("""
                        INSERT INTO reminders (user_id, channel_id, remind_at, message)
                        VALUES (?, ?, ?, ?)
                        """, (ctx.author.id, ctx.channel.id, local_dt.isoformat(), reminder_message))

        await ctx.respond(f'Reminder "{reminder_message}" saved for {ctx.author.name} at {local_dt.strftime("%H:%M %d.%m.%Y")}')

    except ValueError:
        await ctx.respond('Bad formatting. Parameters: <reminder_message>, dd.mm.yyyy, HH:MM', ephemeral=True)


@bot.slash_command(description='Roll dices, duh!')
async def roll(ctx, diceroll: str):
    given_command = diceroll
    try:
        match = re.fullmatch(r"(\d*)d(\d+)([+-]\d+)?", diceroll)

        if not match:
            await ctx.respond("Rolling " + given_command + ":\nBad formatting. Format: NdN[+N/-N]")
            return

        count = int(match.group(1) or 1)
        size = int(match.group(2))
        modifier = int(match.group(3) or 0)

        if count < 1 or size < 1:
            await ctx.respond("Rolling "+given_command+":\n"+"Number of dices and size cannot be negative.")
            return

        if count > 150:
            await ctx.respond("Rolling "+given_command+":\n"+"I don't have that many dices. Max number is 150.")
            return
        if size > 1000:
            await ctx.respond("Rolling "+given_command+":\n"+"There is no such thing as a d"+str(size)+". Max size is 1000.")
            return

        nums = []
        for i in range(count):
            num = random.randint(1,size)
            nums.append(num)

        sum_nums = sum(nums)
        nums_str =  [str(x) for x in nums]

        if modifier != 0:
            mod_sum = str(sum_nums+modifier)
            sign = "+" if modifier > 0 else "-"
            await ctx.respond("Rolling " + given_command + ":\n" + " ".join(nums_str) +
                " = " + str(sum_nums) + " " + sign + " " + str(abs(modifier)) + " = " + str(mod_sum))
        else:
            await ctx.respond('Rolling '+given_command+':\n'+' '.join(nums_str) + ' = '+str(sum_nums))
    except ValueError:
        await ctx.respond('Rolling '+diceroll+':\n'+'Bad formatting. Format: NdN[+N]')


@bot.slash_command(description='Roll dices for shadowrun, including exploding 6.')
async def sr_roll(ctx, count: int, ex: bool):
    if not str(count).isnumeric():
        await ctx.respond('Bad formatting. Format: N [ex]')
        return
    if count < 1:
        await ctx.respond("Minimum dice amount is 1.")
        return
    if count > 150:
        await ctx.respond("I don't have that many dice. Max number is 150.")
        return

    countstr = str(count)
    succ = 0
    ones = 0
    nums = []

    i = 0
    while i < count:
        rollvalue = random.randint(1,6)
        nums.append(rollvalue)
        if rollvalue == 5:
            succ+=1
        if rollvalue == 6:
            succ+=1
            if ex is True:
                count+=1
        if rollvalue == 1:
            ones+=1

        i+=1

    nums_str = [str(x) for x in nums]
    exstr = ""
    if ex:
       exstr = ' exploding (' + str(count) + ' dices total)'
    await ctx.respond('Rolling ' + countstr + 'd6 '+ exstr + '\n' + ' '.join(nums_str) + '\nSuccesses (5 and 6): '+str(succ)+', Misses (1): '+str(ones))


@bot.slash_command(description='Trefferzone würfeln.')
async def roll_trefferzone(ctx):
    await ctx.respond(f'{ctx.author.name} wurde am {random.choice(trefferzonen)} getroffen.')


@bot.slash_command(description='Did I hear a Rock and Stone?')
async def rock_and_stone(ctx):
    await ctx.respond(f'{random.choice(salutes)}')

###############################################
# ADMIN COMMANDS
###############################################

@bot.slash_command(guild_ids=[KEKSRUNDE, BOT_HOEHLE], description='Print role message to react to.')
@commands.has_any_role(ADMIN_ROLE, BOTBAKA_ADMIN_ROLE)
async def printrolemessage(ctx):
    global role_message_id
    role_list = "Available roles for self-enroll:\n\n"
    if ctx.guild_id == KEKSRUNDE:
        # Ignore test role "Green"
        role_list += "\n".join(f"{emoji} - {role}" for emoji, role in roleList.items() if role != "Green")
    else:
        role_list += "\n".join(f"{emoji} - {role}" for emoji, role in roleList.items())

    # await ctx.respond("Sending role message...", ephemeral=True)
    message_obj = await ctx.send(role_list)

    for emoji, role in roleList.items():
        if ctx.guild_id != KEKSRUNDE or role != "Green":
            await message_obj.add_reaction(emoji)

    role_message_id = message_obj.id
    with open(ROLE_MESSAGE_FILE, 'w') as file:
        json.dump([{"role_message_id": role_message_id}], file)


# Bans also users who are not on the server (yet) :))))
@bot.slash_command(guild_ids=[BOT_HOEHLE, KEKSRUNDE], description='Yeetus banitus :)')
@commands.has_permissions(ban_members=True)
@commands.has_any_role(ADMIN_ROLE, BOTBAKA_ADMIN_ROLE)
async def yeet_and_ban(ctx, user_id: str):
    try:
        user_id = int(user_id)
    except ValueError:
        await ctx.respond("Invalid user ID.", ephemeral=True)
        return

    try:
        user = discord.Object(id=user_id)
        await ctx.guild.ban(user)
        await ctx.respond(f"Banned user `{user_id}`.")
    except discord.Forbidden:
        await ctx.respond("I do not have the permission.", ephemeral=True)
    except discord.HTTPException as e:
        await ctx.respond(f"Failed to ban user: {e}", ephemeral=True)


@bot.slash_command(guild_ids=[BOT_HOEHLE], description='List added birthdays.')
@commands.has_any_role(ADMIN_ROLE, BOTBAKA_ADMIN_ROLE)
async def list_bdays(ctx):
    await ctx.defer()

    async with DB_LOCK:
        with closing(sqlite3.connect(DB_PATH)) as conn:
            cursor = conn.cursor()
            cursor.execute("""SELECT id, day, month FROM birthdays ORDER BY month, day""")
            rows = cursor.fetchall()

    if not rows:
        await ctx.followup.send("No birthdays added.")
        return

    birthday_list = []

    for user_id, day, month in rows:
        try:
            user = await bot.fetch_user(int(user_id))
            username = user.display_name
        except discord.NotFound:
            username = f"Unknown user ({user_id})"
        except discord.HTTPException:
            username = f"User ID {user_id} (error)"

        birthday_list.append(f"{username}: {day}. {calendar.month_name[month]}")

    response = "Registered birthdays:\n\n" + "\n".join(birthday_list)
    await ctx.followup.send(response)


@bot.slash_command(guild_ids=[BOT_HOEHLE], description='Shutdown Bot.')
@commands.has_any_role(ADMIN_ROLE, BOTBAKA_ADMIN_ROLE)
async def shutdown(ctx):
    await ctx.respond('Bot was shut down.')
    await bot.close()
    sys.exit(0)


try:
    bot.run(os.environ.get('BOTBAKA'))
except KeyboardInterrupt:
    sys.exit(0)
