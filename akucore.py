#!/usr/bin/env python3
"""
ZIXU CORE – Fully optimized, low latency, multi-bot engine with interactive HTML menu.
Fixed: -zixugod now runs BOTH NC and blitz simultaneously.
"""

import sys
sys.stdout.reconfigure(encoding='utf-8')
import ssl
ssl._create_default_https_context = ssl._create_unverified_context

import asyncio
import json
import os
import random
import time
import logging
from io import BytesIO
from typing import Dict, List, Set, Optional, Tuple
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, ContextTypes, MessageHandler, filters, PrefixHandler, CallbackQueryHandler
from telegram.error import RetryAfter, TimedOut, NetworkError, TelegramError
from telegram.constants import ParseMode
import requests
from gtts import gTTS

BOT_TOKENS = [
"9063972297:AAEbr2kRGX_tyDEv9Mf1NmovElpC4_4FUaA",
"9104455221:AAH0SrSi2sTV4HpfTG2gTplk90K6PimROLc",
"9137288926:AAEG_EF4alMh51oeUnVXf1w6jQoCUzDNHa8",
"9182284701:AAFT2mNbwg2dg7LpIEJcAcJ6xKv_uPi9eT0",
"9143287011:AAFQt0ns7gaZDHUbB9CFkMejfC20nyoxjQk",
"9049823203:AAHN9Fu5rEN7vJ-XKg-M-aMOT2ffM1pDYRU",
"9247944910:AAHexfJECTPeb4G3O8oJ3fZuUBGXmE0qY8M",
"9046194997:AAGpataToIGIqGxadf_xTCd7vfqYwNTznZQ",
"9135844588:AAGaXrSYmMEaEG9N7ekbgtJxBYdCgLGQfLI",
"9178003982:AAH0nZNhYbzcLXSSFXMqLEqIwHxkZ7iMS9A",   
 
]

# ==================== CONFIGURATION ====================

OWNER_ID = 8101294210
SUDO_FILE = "sudo.json"
SAFE_USERS_FILE = "safe_users.json"
GROUPS_FILE = "raid_groups.json"
STICKER_FILE = "stickers.json"
VOICE_CLONES_FILE = "voice_clones.json"
PFP_FOLDER = "pfp_images"
TEMPEST_API_KEY = "sk_e326b337242b09b451e8f18041fd0a7149cc895648e36538"
bot_usernames = []

# ==================== ADMIN RIGHTS ====================
class AdminRights:
    def __init__(self, is_sudo=False):
        self.can_change_info = True
        self.can_invite_users = True
        self.can_pin_messages = True
        self.can_promote_members = True
        self.can_manage_chat = True
        self.can_manage_video_chats = True
        self.is_anonymous = False
        self.can_delete_messages = is_sudo
        self.can_restrict_members = is_sudo

FULL_ADMIN = AdminRights(is_sudo=True)
LIMITED_ADMIN = AdminRights(is_sudo=False)

# ==================== TEXT LISTS ====================
RAID_TEXTS = [
    "×~🌷GAY🌷×~", "~×🌼BITCH🌼×~", "~×🌻LESBIAN🌻×~", "~×🌺CHAPRI🌺×~",
    "~×🌹TMKC🌹×~", "~×🏵️TMR🏵×~️", "~×🪷TMKB🪷×~", "~×💮CHUS💮×~",
    "~×🌸HAKLE🌸×~", "~×🌷GAREEB🌷×~", "~×🌼RANDY🌼×~", "~×🌻POOR🌻×~",
    "~×🌺TATTI🌺×~", "~×🌹CHOR🌹×~", "~×🏵️CHAMAR🏵️×~",
    "~×🪷SPERM COLLECTOR🪷×~", "~×💮CHUTI LULLI💮×~",
    "~×🌸KALWA🌸×~", "~×🌷CHUD🌷×~", "~×🌼CHUTKHOR🌼×~",
    "चुदाई", "उठक बैठक लगा", "तेरी माँ muzan चोदे 🩸",
    "ओय कमजोर", "लंड चूस", "पिल्लै", "ᴛᴍᴋʙ ᴍᴇɪ ʙʟᴏᴏᴅ ᴅᴇᴍᴏɴ ᴀʀᴛ 🥶", "कमजोर टट्टा",
]

PERSONAL_TEXTS = [
    "{name} ×~🌷GAY🌷×~", "{name} ~×🌼BITCH🌼×~",
    "{name} 𝗨𝗧𝗧 𝗝𝗔𝗢 𝗥𝗔𝗡𝗗𝗬 ×~🌺×~", "{name} Try ma randy ×~🌻×~",
    "{name} bina ruke thukai hogi teri ×~🏵️×~",
]

REACTIONS = ["👍","👎","❤️","🔥","🥰","😁","🤔","🤯","😱","🤬","😢","🎉","🤩","🤮","💩","🙏","👏","🤝","🤡","💀"]
COPYPASTAS = ["Navy Seal Copypasta: What the fuck did you just fucking say about me...", "Lorem Ipsum..."]
TEXT_ARTS = ["\n╔══════════════╗\n║   ZIXU CORE  ║\n║   DOMINANCE  ║\n╚══════════════╝\n"]

# ==================== EMOJI SETS ====================
FIRE_EMOJIS = ["🔥","🌋","💥","⚡","☄️","🌪️","🏜️","🌶️","♨️","🧨","💣","🪓","⚔️","🗡️","🏹","💢","❤️‍🔥","🥵","😤","👹","👺"]
WATER_EMOJIS = ["💧","🌊","🐋","🐬","🐟","🐠","🐡","🦈","🐙","🦑","🦐","🦞","🦀","🐚","🌸","💦"]
LAVA_EMOJIS = ["🌋","🔥","💥","🫨","♨️","🟠","🟡","🔴","☄️","⚡","💢","😤","🥵"]
HELL_EMOJIS = ["👹","👺","😈","💀","☠️","🔱","🩸","🕷","🕸","🦇","🌑","🖤","🔮","⚰️","🪦"]
SYMBOL_LIST = ["×","~","•","★","☆","▲","▼","◆","◇","■","□","●","○","✦","✧","⚡","✨","💫","🔱","⚜️","🏵","❋"]
FLAG_NC_EMOJIS = ["🇮🇳","🇺🇸","🇬🇧","🇨🇦","🇦🇺","🇩🇪","🇫🇷","🇯🇵","🇰🇷","🇨🇳","🇷🇺","🇧🇷"]
COUNTRY_EMOJIS = FLAG_NC_EMOJIS
FIRE_WATER_EMOJIS = ["🔥","💧","🌊","🔥","💧"]
MOON_EMOJIS = ["🌑","🌒","🌓","🌔","🌕","🌖","🌗","🌘"]
HEART_EMOJIS = ["❤️","🧡","💛","💚","💙","💜","🖤","🤍","🤎","💔","❤️‍🔥"]
NCEMO_EMOJIS = ["🗿","👑","🩵","🔱","🌷","❤️‍🩹","👞","🤮","🤣","😭","💔","🥺","😁","👿","🚀","🔥"]
exonc_TEXTS = ["💀","🔥","⚡","🎯","💥","🎪","🎭","👑","🔱","⚜️","💫","⭐","🌟","✨","🎀","❤️","🖤"]

# ==================== VOICE CHARACTERS ====================
VOICE_CHARACTERS = {
    1: {"name": "Urokodaki", "voice_id": "VR6AewLTigWG4xSOukaG", "description": "Deep Indian voice"},
    2: {"name": "Kanae", "voice_id": "EXAVITQu4vr4xnSDxMaL", "description": "Cute sweet voice"},
    3: {"name": "Uppermoon", "voice_id": "AZnzlk1XvdvUeBnXmlld", "description": "Creepy dark deep voice"},
    4: {"name": "Tanjiro", "voice_id": "VR6AewLTigWG4xSOukaG", "description": "Heroic determined voice"},
    5: {"name": "Nezuko", "voice_id": "EXAVITQu4vr4xnSDxMaL", "description": "Cute mute sounds"},
    6: {"name": "Zenitsu", "voice_id": "AZnzlk1XvdvUeBnXmlld", "description": "Scared whiny voice"},
    7: {"name": "Inosuke", "voice_id": "VR6AewLTigWG4xSOukaG", "description": "Wild aggressive voice"},
    8: {"name": "Muzan", "voice_id": "AZnzlk1XvdvUeBnXmlld", "description": "Evil mastermind voice"},
    9: {"name": "Shinobu", "voice_id": "EXAVITQu4vr4xnSDxMaL", "description": "Gentle but deadly voice"},
    10: {"name": "Giyu", "voice_id": "VR6AewLTigWG4xSOukaG", "description": "Silent serious voice"},
}

# ==================== SPAM TEXTS ====================
_SPAM_BASE = [
    "✦–✦<target> ᴛʜᴇʏ ᴡᴇʀᴇ ᴡᴀʀɴᴇᴅ ᴛʜᴇʏ ᴡᴇʀᴇ ᴛᴀʀɢᴇᴛᴇᴅ ✦–✦\n"*10,
    "ʀᴀɴᴅɪ ᴋᴇ ᴘɪʟʟᴇ <target> ᴛᴇʀɪ ᴍᴀᴀ ᴄʜᴜᴅᴀɪ ʙᴀɴᴇɢɪ -/- ❤️‍🩹\n"*10,
]
SPAM_TEXTS = _SPAM_BASE * 10
SLIDE_TEXTS = [
    "Cp cp mein maja ny bolke app अपनी माँ कितने अच्छे से चूदwate हो😎🔥😎🔥😎",
    "तेरी माँ को इतना चोदा है मैंने \nअपनी माँ से पूछ आज भी याद करती होगी मुझे 🙈🔥🙈🔥🙈",
    "चल GK का question है तेरी माँ कब कब chudi ? 🔥🔥\n\nOption\n1. पूरे दिन\n2. Opt 1\n3. Opt 2\n4. उपर्युक्त सभी",
    "तेरी माँ को canteen में lejaa के चोदूँ सबके सामने तो अच्छा लगेगा ?? 😎🔥",
    "No matter what you replied Just तेरी माँ रंडी",
]

# ==================== INTERACTIVE MENU UI ====================
MENU_SECTIONS = {
    "flood": (
        "💣 <b>FLOOD &amp; BLITZ</b>\n"
        "<blockquote>"
        "<code>-flood</code> [n] [txt] — Fast spam\n"
        "<code>-rush</code> [n] [txt] — Burst swipe\n"
        "<code>-blitz</code> [txt] — Continuous raid\n"
        "<code>-stopblitz</code> — Stop blitz\n"
        "<code>-charstorm</code> [word] — Letter-by-letter\n"
        "<code>-timerbomb</code> [sec] — Live countdown\n"
        "<code>-pingflood</code> [n] [reply] — Tag spam\n"
        "<code>-soloblitz</code> [n] [reply] — Target raid"
        "</blockquote>"
    ),
    "nc": (
        "🔥 <b>TITLE SHIFTERS</b>\n"
        "<blockquote>"
        "<code>-blazenc</code> • <code>-aquanc</code> • <code>-magmanc</code> [txt]\n"
        "<code>-demonnc</code> • <code>-glyphnc</code> • <code>-nationnc</code> [txt]\n"
        "<code>-globenc</code> • <code>-clashnc</code> • <code>-lunarnc</code> [txt]\n"
        "<code>-toxicnc</code> • <code>-heartnc</code> [txt]\n"
        "<code>-cybernc</code> • <code>-cyberfast</code> • <code>-cybergod</code> [txt]\n"
        "<code>-zixunc</code> [txt] — Ultra God NC\n"
        "<code>-haltnc</code> • <code>-haltcyber</code> • <code>-haltzixunc</code>"
        "</blockquote>"
    ),
    "lock": (
        "🎯 <b>LOCK &amp; WIPE</b>\n"
        "<blockquote>"
        "<code>-lockreply</code> / <code>-unlockreply</code> [reply]\n"
        "<code>-swarmreply</code> / <code>-stopswarm</code> [reply]\n"
        "<code>-autowipe</code> / <code>-stopwipe</code> [reply]\n"
        "<code>-execute</code> / <code>-stopexecute</code> [reply]\n"
        "<code>-autoreact</code> / <code>-stopreact</code> [emoji]\n"
        "<code>-resetlocks</code> — Clear all targets"
        "</blockquote>"
    ),
    "media": (
        "🖼️ <b>MEDIA &amp; PFP LOOP</b>\n"
        "<blockquote>"
        "<code>-grabpfp</code> / <code>-cyclepfp</code> / <code>-haltpfp</code>\n"
        "<code>-grabpic</code> / <code>-cyclepic</code> / <code>-haltpic</code>\n"
        "<code>-grabchatpfp</code> / <code>-cyclechatpfp</code> / <code>-haltchatpfp</code>"
        "</blockquote>\n\n"
        "🎭 <b>STICKER &amp; VOICE</b>\n"
        "<blockquote>"
        "<code>-grabpack</code> — Save sticker\n"
        "<code>-packburst</code> [n] — Burst stickers\n"
        "<code>-packloop</code> / <code>-haltpack</code> — Sticker loop\n"
        "<code>-charvoice</code> [1-10] [txt] — Anime VN\n"
        "<code>-deepvn</code> [txt] — Tempest voice\n"
        "<code>-copyvoice</code> [name] — Clone VN (reply)\n"
        "<code>-speakclone</code> [name] [txt] — Use clone\n"
        "<code>-voicelist</code> — Saved clones\n"
        "<code>-fatality</code> [name] — Game over drop"
        "</blockquote>"
    ),
    "admin": (
        "🛡️ <b>GROUP &amp; LOCKDOWN</b>\n"
        "<blockquote>"
        "<code>-linkchat</code> • <code>-unlinkchat</code> • <code>-chatlist</code>\n"
        "<code>-globalblitz</code> [n] [txt] — Raid all chats\n"
        "<code>-lockdown</code> [title] / <code>-unlockdown</code>"
        "</blockquote>\n\n"
        "👑 <b>ADMIN &amp; STAFF</b>\n"
        "<blockquote>"
        "<code>-addmod</code> • <code>-delmod</code> • <code>-modlist</code>\n"
        "<code>-shield</code> / <code>-unshield</code> — Safe list\n"
        "<code>-crown</code> / <code>-uncrown</code> — Promote/Demote\n"
        "<code>-crownbots</code> / <code>-crownall</code> — Mass crown"
        "</blockquote>"
    ),
    "squad": (
        "⚡ <b>ZIXU GODMODE &amp; SQUAD</b>\n"
        "<blockquote>"
        "<code>-zixugod</code> [txt] — NC + Blitz dual engine\n"
        "<code>-stopzixugod</code> — Halt ZIXU Godmode\n"
        "<code>-deploy</code> — Summon missing bots\n"
        "<code>-scanbots</code> — Check missing squad bots\n"
        "<code>-vanish</code> — Leave current chat\n"
        "<code>-killall</code> — Emergency stop all tasks"
        "</blockquote>\n\n"
        "⚙️ <b>SYSTEM &amp; TELEMETRY</b>\n"
        "<blockquote>"
        "<code>-awake</code> • <code>-menu</code> • <code>-pulse</code>\n"
        "<code>-runtime</code> • <code>-stats</code> • <code>-uid</code>\n"
        "<code>-pace</code> [spam=0.15 nc=0.007 delete=0.03]"
        "</blockquote>"
    ),
}

def get_main_menu() -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton("💣 Flood & Blitz", callback_data="menu_flood"),
            InlineKeyboardButton("🔥 Title Shifters", callback_data="menu_nc"),
        ],
        [
            InlineKeyboardButton("🎯 Lock & Wipe", callback_data="menu_lock"),
            InlineKeyboardButton("🖼️ Media & Voice", callback_data="menu_media"),
        ],
        [
            InlineKeyboardButton("👑 Admin & Groups", callback_data="menu_admin"),
            InlineKeyboardButton("⚡ Godmode & Squad", callback_data="menu_squad"),
        ],
        [
            InlineKeyboardButton("❌ Close Menu", callback_data="menu_close"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)

def get_section_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🔙 Back", callback_data="menu_main"),
            InlineKeyboardButton("❌ Close", callback_data="menu_close"),
        ]
    ])

def get_menu_header() -> str:
    return (
        "⚡ <b>ZIXU CORE — COMMAND MATRIX</b>\n"
        "<blockquote>"
        "🤖 <b>Active Squad:</b> <code>{bots}</code> bots online\n"
        "⌨️ <b>Prefixes:</b> <code>-</code> or <code>/</code>\n"
        "Select a module below to inspect commands."
        "</blockquote>"
    ).format(bots=len(bots))

# ==================== GLOBAL STATE (OPTIMIZED) ====================
class MegaState:
    def __init__(self):
        self.sudo_users: Set[int] = {OWNER_ID}
        self.safe_users: Set[int] = set()
        self.safe_usernames: Dict[str, int] = {}
        self.raid_groups: Set[int] = set()

        # Active flags per chat
        self.nc_active: Dict[int, Tuple[bool, List[str]]] = {}
        self.exonc_active: Dict[int, bool] = {}
        self.iraid_active: Dict[int, bool] = {}
        self.slay_active: Dict[int, int] = {}
        self.ayugodmode_active: Dict[int, bool] = {}
        self.ncbaap_active: Dict[int, bool] = {}
        self.sticker_spam_active: Dict[int, bool] = {}
        self.photo_loop_active: Dict[int, bool] = {}
        self.grouppfp_active: Dict[int, bool] = {}

        # Target sets
        self.slide_targets: Set[int] = set()
        self.slidespam_targets: Set[int] = set()
        self.delete_targets: Set[int] = set()

        # Reaction spam
        self.active_reactions: Dict[int, str] = {}

        # Stickers
        self.stickers: Dict[int, List[str]] = {}

        # PFP and photos
        self.pfp_images: Dict[str, List[str]] = {}
        self.pfp_active: Dict[str, bool] = {}
        self.chat_photos: Dict[int, List[bytes]] = {}

        # Voice clones
        self.voice_clones: Dict[str, str] = {}

        # Speed settings
        self.delete_delay = 0.03
        self.spam_delay = 0.15
        self.nc_speed = 0.007
        self.pfp_speed = 0.3

        # Cache
        self.known_chats: Set[int] = set()
        self.known_users: Set[int] = set()
        self.start_time = time.time()

        self.load_data()

    def load_data(self):
        try:
            if os.path.exists(SUDO_FILE):
                with open(SUDO_FILE, "r") as f:
                    self.sudo_users = set(json.load(f))
                    self.sudo_users.add(OWNER_ID)
        except:
            pass
        try:
            if os.path.exists(SAFE_USERS_FILE):
                with open(SAFE_USERS_FILE, "r") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        self.safe_users = set(data.get("user_ids", []))
                        self.safe_usernames = data.get("usernames", {})
                    else:
                        self.safe_users = set(data)
        except:
            pass
        try:
            if os.path.exists(GROUPS_FILE):
                with open(GROUPS_FILE, "r") as f:
                    self.raid_groups = set(json.load(f))
        except:
            pass
        try:
            if os.path.exists(STICKER_FILE):
                with open(STICKER_FILE, "r") as f:
                    self.stickers = {int(k): v for k, v in json.load(f).items()}
        except:
            pass
        try:
            if os.path.exists(VOICE_CLONES_FILE):
                with open(VOICE_CLONES_FILE, "r") as f:
                    self.voice_clones = json.load(f)
        except:
            pass
        if not os.path.exists(PFP_FOLDER):
            os.makedirs(PFP_FOLDER)

    def save_sudo(self):
        with open(SUDO_FILE, "w") as f:
            json.dump(list(self.sudo_users), f)

    def save_safe_users(self):
        with open(SAFE_USERS_FILE, "w") as f:
            json.dump({"user_ids": list(self.safe_users), "usernames": self.safe_usernames}, f)

    def save_groups(self):
        with open(GROUPS_FILE, "w") as f:
            json.dump(list(self.raid_groups), f)

    def save_stickers(self):
        with open(STICKER_FILE, "w") as f:
            json.dump({str(k): v for k, v in self.stickers.items()}, f)

    def save_voice_clones(self):
        with open(VOICE_CLONES_FILE, "w") as f:
            json.dump(self.voice_clones, f)

    def is_sudo(self, user_id: int) -> bool:
        return user_id in self.sudo_users

    def is_safe(self, user_id: int, username: str = None) -> bool:
        return user_id in self.safe_users or (username and username in self.safe_usernames)

state = MegaState()
apps = []
bots = []

# ==================== FLOOD CONTROL ====================
flood_wait: Dict[str, float] = {}

async def smart_send(bot, chat_id: int, text: str, **kwargs) -> bool:
    token = str(bot.token)
    now = time.time()
    if token in flood_wait and now < flood_wait[token]:
        await asyncio.sleep(flood_wait[token] - now + 0.1)
    try:
        await bot.send_message(chat_id, text, **kwargs)
        flood_wait.pop(token, None)
        return True
    except RetryAfter as e:
        flood_wait[token] = now + e.retry_after
        await asyncio.sleep(e.retry_after + 0.2)
        return False
    except (TimedOut, NetworkError):
        await asyncio.sleep(0.5)
        return False
    except TelegramError:
        return False

async def smart_set_title(bot, chat_id: int, title: str) -> bool:
    try:
        await bot.set_chat_title(chat_id, title)
        return True
    except RetryAfter as e:
        await asyncio.sleep(e.retry_after + 0.1)
        return False
    except Exception:
        return False

# ==================== DECORATORS ====================
def only_sudo(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not state.is_sudo(update.effective_user.id):
            try:
                await update.message.reply_text("❌ [ZIXU CORE] Only authorized mods can use this.")
            except:
                pass
            return
        return await func(update, context)
    return wrapper

def only_owner(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.effective_user.id != OWNER_ID:
            try:
                await update.message.reply_text("❌ [ZIXU CORE] Only owner can use this.")
            except:
                pass
            return
        return await func(update, context)
    return wrapper

# ==================== HELPER FUNCTIONS ====================
async def get_target_user(update: Update, context: ContextTypes.DEFAULT_TYPE) -> Optional[int]:
    if update.message.reply_to_message:
        return update.message.reply_to_message.from_user.id
    if update.message.entities:
        for entity in update.message.entities:
            if entity.type == 'text_mention':
                return entity.user.id
    if context.args:
        arg = context.args[0]
        try:
            return int(arg)
        except ValueError:
            if arg.startswith("@"):
                try:
                    chat = await context.bot.get_chat(arg)
                    return chat.id
                except:
                    pass
    return None

async def get_mention_from_id(context: ContextTypes.DEFAULT_TYPE, uid: int) -> str:
    try:
        user = await context.bot.get_chat(uid)
        return f"[{user.first_name}](tg://user?id={uid})"
    except:
        return f"`{uid}`"

# ==================== BASIC COMMANDS & MENU ====================
async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_text = (
        "⚡ <b>ZIXU CORE — MULTI-BOT ENGINE</b>\n"
        "<blockquote>"
        "🚀 High-speed async multi-bot framework online.\n"
        f"🤖 <b>Active Nodes:</b> <code>{len(bots)}</code>\n"
        "📌 Tap below or type <code>-menu</code> to open controls."
        "</blockquote>"
    )
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🎛️ Open Command Menu", callback_data="menu_main")]
    ])
    await update.message.reply_text(
        welcome_text,
        parse_mode=ParseMode.HTML,
        reply_markup=keyboard,
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        get_menu_header(),
        parse_mode=ParseMode.HTML,
        reply_markup=get_main_menu(),
    )

async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await query.answer()
    data = query.data

    if data == "menu_close":
        try:
            await query.message.delete()
        except TelegramError:
            try:
                await query.edit_message_text("🔒 <b>ZIXU CORE Menu Closed.</b>", parse_mode=ParseMode.HTML)
            except TelegramError:
                pass
        return

    if data == "menu_main":
        try:
            await query.edit_message_text(
                get_menu_header(),
                parse_mode=ParseMode.HTML,
                reply_markup=get_main_menu(),
            )
        except TelegramError:
            pass
        return

    section_key = data.replace("menu_", "", 1)
    if section_key in MENU_SECTIONS:
        try:
            await query.edit_message_text(
                MENU_SECTIONS[section_key],
                parse_mode=ParseMode.HTML,
                reply_markup=get_section_keyboard(),
            )
        except TelegramError:
            pass

async def ping_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    start = time.time()
    msg = await update.message.reply_text("🏓 ZIXU CORE Pinging...")
    await msg.edit_text(
        f"🏓 <b>ZIXU CORE Pulse:</b> <code>{round((time.time() - start) * 1000)}ms</code>",
        parse_mode=ParseMode.HTML,
    )

async def uptime_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uptime = time.time() - state.start_time
    h, rem = divmod(int(uptime), 3600)
    m, s = divmod(rem, 60)
    await update.message.reply_text(
        f"⏰ <b>ZIXU CORE Runtime:</b> <code>{h}h {m}m {s}s</code>\n🤖 <b>Active Bots:</b> <code>{len(bots)}</code>",
        parse_mode=ParseMode.HTML,
    )

async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"📊 <b>ZIXU CORE TELEMETRY</b>\n\n"
        f"🤖 Bots: <code>{len(bots)}</code>\n"
        f"👑 Mods: <code>{len(state.sudo_users)}</code>\n"
        f"🛡️ Shielded: <code>{len(state.safe_users)}</code>\n"
        f"🌐 Linked Chats: <code>{len(state.raid_groups)}</code>\n\n"
        f"⚡ Pace: Delete=<code>{state.delete_delay}s</code> | Flood=<code>{state.spam_delay}s</code> | NC=<code>{state.nc_speed}s</code>",
        parse_mode=ParseMode.HTML,
    )

async def myid_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"🆔 <b>Your UID:</b> <code>{update.effective_user.id}</code>",
        parse_mode=ParseMode.HTML,
    )

async def delay_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text(
            f"⚡ Current pace: spam={state.spam_delay}s, nc={state.nc_speed}s, delete={state.delete_delay}s\n"
            f"Usage: -pace spam=0.2 nc=0.01 delete=0.03"
        )
    for arg in context.args:
        if '=' in arg:
            key, val = arg.split('=', 1)
            try:
                v = float(val)
                if key == 'spam':
                    state.spam_delay = max(0.05, v)
                elif key == 'nc':
                    state.nc_speed = max(0.003, v)
                elif key == 'delete':
                    state.delete_delay = max(0.01, v)
            except:
                pass
    await update.message.reply_text(
        f"✅ [ZIXU CORE] Pace updated: spam={state.spam_delay}s, nc={state.nc_speed}s, delete={state.delete_delay}s"
    )

# ==================== SUDO / MOD MANAGEMENT ====================
@only_owner
async def beta_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        user_id = update.message.reply_to_message.from_user.id
    elif context.args:
        try:
            user_id = int(context.args[0])
        except:
            return await update.message.reply_text("❌ Invalid UID. Usage: -addmod <uid> or reply")
    else:
        return await update.message.reply_text("❌ Reply to a user or provide UID. Usage: -addmod <uid>")
    state.sudo_users.add(user_id)
    state.save_sudo()
    await update.message.reply_text(f"✅ [ZIXU CORE] Added mod: `{user_id}`", parse_mode=ParseMode.MARKDOWN)

@only_owner
async def delsudo_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        user_id = update.message.reply_to_message.from_user.id
    elif context.args:
        try:
            user_id = int(context.args[0])
        except:
            return await update.message.reply_text("❌ Invalid UID. Usage: -delmod <uid> or reply")
    else:
        return await update.message.reply_text("❌ Reply to a user or provide UID. Usage: -delmod <uid>")
    if user_id == OWNER_ID:
        return await update.message.reply_text("❌ Cannot remove ZIXU CORE owner")
    state.sudo_users.discard(user_id)
    state.save_sudo()
    await update.message.reply_text(f"✅ [ZIXU CORE] Removed mod: `{user_id}`", parse_mode=ParseMode.MARKDOWN)

@only_sudo
async def listsudo_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    sudo_list = "\n".join([f"• `{uid}`" for uid in state.sudo_users])
    await update.message.reply_text(f"👑 *ZIXU CORE Mods:*\n{sudo_list}", parse_mode=ParseMode.MARKDOWN)

@only_sudo
async def safe_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        user = update.message.reply_to_message.from_user
        user_id, username = user.id, user.username
    elif context.args:
        arg = context.args[0]
        if arg.startswith("@"):
            username, user_id = arg[1:], None
        else:
            try:
                user_id, username = int(arg), None
            except:
                return await update.message.reply_text("❌ Invalid input. Usage: -shield <uid/@user>")
    else:
        return await update.message.reply_text("❌ Reply or provide UID/username. Usage: -shield <uid/@user>")
    if user_id:
        state.safe_users.add(user_id)
    if username:
        state.safe_usernames[username] = user_id or 0
    state.save_safe_users()
    await update.message.reply_text("🛡️ [ZIXU CORE] Added to shield list")

@only_sudo
async def unsafe_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        user = update.message.reply_to_message.from_user
        user_id, username = user.id, user.username
    elif context.args:
        arg = context.args[0]
        if arg.startswith("@"):
            username, user_id = arg[1:], None
        else:
            try:
                user_id, username = int(arg), None
            except:
                return await update.message.reply_text("❌ Invalid input. Usage: -unshield <uid/@user>")
    else:
        return await update.message.reply_text("❌ Reply or provide UID/username. Usage: -unshield <uid/@user>")
    if user_id:
        state.safe_users.discard(user_id)
    if username:
        state.safe_usernames.pop(username, None)
    state.save_safe_users()
    await update.message.reply_text("✅ [ZIXU CORE] Removed from shield list")

# ==================== PROMOTE / DEMOTE (CROWN) ====================
@only_sudo
async def promote_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    target_id = await get_target_user(update, context)
    if not target_id:
        return await update.message.reply_text("⚠️ Reply to a user, tag them, or provide UID/username. Usage: -crown <user>")
    is_sudo_or_owner = (target_id in state.sudo_users or target_id == OWNER_ID)
    is_bot = any(bot.id == target_id for bot in bots)
    rights = FULL_ADMIN if (is_sudo_or_owner or is_bot) else LIMITED_ADMIN
    chat_id = update.effective_chat.id
    for bot in bots:
        try:
            await bot.promote_chat_member(
                chat_id=chat_id, user_id=target_id,
                can_change_info=rights.can_change_info,
                can_delete_messages=rights.can_delete_messages,
                can_invite_users=rights.can_invite_users,
                can_restrict_members=rights.can_restrict_members,
                can_pin_messages=rights.can_pin_messages,
                can_promote_members=rights.can_promote_members,
                can_manage_chat=rights.can_manage_chat,
                can_manage_video_chats=rights.can_manage_video_chats,
                is_anonymous=rights.is_anonymous
            )
            mention = await get_mention_from_id(context, target_id)
            await update.message.reply_text(f"👑 {mention} crowned successfully.", parse_mode=ParseMode.MARKDOWN)
            return
        except:
            continue
    await update.message.reply_text("❌ [ZIXU CORE] Failed to crown. Check bot admin rights.")

@only_sudo
async def demote_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    target_id = await get_target_user(update, context)
    if not target_id:
        return await update.message.reply_text("⚠️ Reply to a user, tag them, or provide UID/username. Usage: -uncrown <user>")
    chat_id = update.effective_chat.id
    for bot in bots:
        try:
            await bot.promote_chat_member(
                chat_id=chat_id, user_id=target_id,
                can_change_info=False, can_delete_messages=False, can_invite_users=False,
                can_restrict_members=False, can_pin_messages=False, can_promote_members=False,
                can_manage_chat=False, can_manage_video_chats=False, is_anonymous=False
            )
            mention = await get_mention_from_id(context, target_id)
            await update.message.reply_text(f"🛑 {mention} uncrowned.", parse_mode=ParseMode.MARKDOWN)
            return
        except:
            continue
    await update.message.reply_text("❌ [ZIXU CORE] Failed to uncrown.")

@only_sudo
async def promoteallbots_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    success = 0
    for bot in bots:
        try:
            await bot.promote_chat_member(
                chat_id=chat_id, user_id=bot.id,
                can_change_info=True, can_delete_messages=True, can_invite_users=True,
                can_restrict_members=True, can_pin_messages=True, can_promote_members=True,
                can_manage_chat=True, can_manage_video_chats=True, is_anonymous=False
            )
            success += 1
        except:
            continue
    await update.message.reply_text(f"🤖 [ZIXU CORE] Crowned {success} out of {len(bots)} bots.")

@only_sudo
async def promoteall_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not state.known_users:
        return await update.message.reply_text("⚠️ No known users cached yet.")
    msg = await update.message.reply_text("⏳ [ZIXU CORE] Crowning all known users...")
    success = 0
    for uid in list(state.known_users):
        try:
            await context.bot.promote_chat_member(
                chat_id=chat_id, user_id=uid,
                can_change_info=True, can_delete_messages=False, can_invite_users=True,
                can_restrict_members=False, can_pin_messages=True, can_promote_members=True,
                can_manage_chat=True, can_manage_video_chats=True, is_anonymous=False
            )
            success += 1
        except:
            continue
    await msg.edit_text(f"✅ [ZIXU CORE] Crowned {success} users.")

# ==================== FLOOD & BLITZ COMMANDS ====================
@only_sudo
async def spam_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        return await update.message.reply_text("Usage: -flood <count> <text>")
    try:
        count, text = min(int(context.args[0]), 500), " ".join(context.args[1:])
    except:
        return await update.message.reply_text("❌ Invalid count. Usage: -flood <count> <text>")
    chat_id = update.effective_chat.id
    await update.message.reply_text(f"💣 [ZIXU CORE] Flooding {count} messages")
    async def worker(bot):
        for _ in range(count):
            if not await smart_send(bot, chat_id, text):
                break
            await asyncio.sleep(state.spam_delay)
    await asyncio.gather(*[worker(bot) for bot in bots])

@only_sudo
async def swipe_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        return await update.message.reply_text("Usage: -rush <count> <text>")
    try:
        count, text = min(int(context.args[0]), 500), " ".join(context.args[1:])
    except:
        return await update.message.reply_text("❌ Invalid count. Usage: -rush <count> <text>")
    chat_id = update.effective_chat.id
    await update.message.reply_text(f"💨 [ZIXU CORE] Rushing {count} messages")
    async def worker(bot):
        for _ in range(count):
            try:
                await bot.send_message(chat_id, text)
                await asyncio.sleep(0.05)
            except:
                break
    await asyncio.gather(*[worker(bot) for bot in bots])

@only_sudo
async def iraid_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("Usage: -blitz <target_text>")
    base = " ".join(context.args)
    chat_id = update.effective_chat.id
    if state.iraid_active.get(chat_id):
        return await update.message.reply_text("⚠️ Blitz already running, use -stopblitz")
    state.iraid_active[chat_id] = True
    await update.message.reply_text(f"💥 [ZIXU CORE] Blitz started on `{base}`", parse_mode=ParseMode.MARKDOWN)
    async def worker(bot):
        while state.iraid_active.get(chat_id):
            text = random.choice(SPAM_TEXTS).replace("<target>", base)
            if not await smart_send(bot, chat_id, text):
                await asyncio.sleep(0.5)
            await asyncio.sleep(state.spam_delay)
    for bot in bots:
        asyncio.create_task(worker(bot))

@only_sudo
async def stopiraid_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.iraid_active[update.effective_chat.id] = False
    await update.message.reply_text("✅ [ZIXU CORE] Blitz stopped")

# ==================== TITLE SHIFTERS (NC) ====================
def make_nc(emoji_list):
    @only_sudo
    async def start_nc(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            return await update.message.reply_text(f"Usage: -{update.message.text.split()[0][1:]} <text>")
        name = " ".join(context.args)
        chat_id = update.effective_chat.id
        state.nc_active[chat_id] = (True, emoji_list)
        await update.message.reply_text(f"🔥 [ZIXU CORE] Title shifter started: {name}")
        async def worker(bot):
            idx = 0
            while state.nc_active.get(chat_id, (False, []))[0]:
                try:
                    e = emoji_list[idx % len(emoji_list)]
                    await smart_set_title(bot, chat_id, f"{e} {name} {e}")
                    idx += 1
                    await asyncio.sleep(state.nc_speed)
                except:
                    await asyncio.sleep(0.2)
        for bot in bots:
            asyncio.create_task(worker(bot))
    return start_nc

firenc_cmd = make_nc(FIRE_EMOJIS)
waternc_cmd = make_nc(WATER_EMOJIS)
lavanc_cmd = make_nc(LAVA_EMOJIS)
hellnc_cmd = make_nc(HELL_EMOJIS)
flagnc_cmd = make_nc(FLAG_NC_EMOJIS)
conemo_cmd = make_nc(COUNTRY_EMOJIS)
revofavnc_cmd = make_nc(FIRE_WATER_EMOJIS)
ncmoon_cmd = make_nc(MOON_EMOJIS)

@only_sudo
async def symbolnc_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("Usage: -glyphnc <text>")
    name = " ".join(context.args)
    chat_id = update.effective_chat.id
    state.nc_active[chat_id] = (True, [])
    await update.message.reply_text(f"✦ [ZIXU CORE] Glyph NC started: {name}")
    async def worker(bot):
        while state.nc_active.get(chat_id, (False, []))[0]:
            try:
                s = [random.choice(SYMBOL_LIST) for _ in range(4)]
                await smart_set_title(bot, chat_id, f"{s[0]}{s[1]} {name} {s[2]}{s[3]}")
                await asyncio.sleep(state.nc_speed)
            except:
                await asyncio.sleep(0.2)
    for bot in bots:
        asyncio.create_task(worker(bot))

@only_sudo
async def alrnc_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("Usage: -toxicnc <text>")
    name = " ".join(context.args)
    chat_id = update.effective_chat.id
    state.nc_active[chat_id] = (True, [])
    async def worker(bot):
        idx = 0
        while state.nc_active.get(chat_id, (False, []))[0]:
            try:
                e = HEART_EMOJIS[idx % len(HEART_EMOJIS)]
                await smart_set_title(bot, chat_id, f"{name} ᴛʜᴇʀɪ ᴍᴀᴀ ᴄʜᴜᴅᴀɪ ({e})")
                idx += 1
                await asyncio.sleep(state.nc_speed)
            except:
                await asyncio.sleep(0.2)
    for bot in bots:
        asyncio.create_task(worker(bot))
    await update.message.reply_text("💀 [ZIXU CORE] Toxic NC started")

@only_sudo
async def lovenc_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("Usage: -heartnc <text>")
    name = " ".join(context.args)
    chat_id = update.effective_chat.id
    state.nc_active[chat_id] = (True, [])
    async def worker(bot):
        idx = 0
        while state.nc_active.get(chat_id, (False, []))[0]:
            try:
                e = HEART_EMOJIS[idx % len(HEART_EMOJIS)]
                await smart_set_title(bot, chat_id, f"{name} {e}")
                idx += 1
                await asyncio.sleep(state.nc_speed)
            except:
                await asyncio.sleep(0.2)
    for bot in bots:
        asyncio.create_task(worker(bot))
    await update.message.reply_text("❤️ [ZIXU CORE] Heart NC started")

@only_sudo
async def ncbaap_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("Usage: -zixunc <text>")
    name = " ".join(context.args)
    chat_id = update.effective_chat.id
    state.ncbaap_active[chat_id] = True
    await update.message.reply_text("💀 [ZIXU CORE] Ultra God NC started")
    patterns = [
        lambda: f"{name} {random.choice(RAID_TEXTS)}",
        lambda: f"{name} {random.choice(NCEMO_EMOJIS)}",
        lambda: f"{random.choice(RAID_TEXTS)} {name}",
        lambda: f"{random.choice(NCEMO_EMOJIS)} {name}"
    ]
    async def worker(bot):
        while state.ncbaap_active.get(chat_id):
            try:
                for _ in range(3):
                    await smart_set_title(bot, chat_id, random.choice(patterns)())
                    await asyncio.sleep(0.02)
                await asyncio.sleep(0.1)
            except:
                await asyncio.sleep(0.2)
    for bot in bots:
        asyncio.create_task(worker(bot))

@only_sudo
async def exonc_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("Usage: -cybernc <text>")
    name = " ".join(context.args)
    chat_id = update.effective_chat.id
    state.exonc_active[chat_id] = True
    await update.message.reply_text("⚡ [ZIXU CORE] Cyber NC started")
    async def worker(bot):
        idx = 0
        while state.exonc_active.get(chat_id):
            try:
                s = exonc_TEXTS[idx % len(exonc_TEXTS)]
                await smart_set_title(bot, chat_id, f"{name} {s}")
                idx += 1
                await asyncio.sleep(0.1)
            except:
                await asyncio.sleep(0.2)
    for bot in bots:
        asyncio.create_task(worker(bot))

@only_sudo
async def exoncfast_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("Usage: -cyberfast <text>")
    name = " ".join(context.args)
    chat_id = update.effective_chat.id
    state.exonc_active[chat_id] = True
    async def worker(bot):
        while state.exonc_active.get(chat_id):
            try:
                for _ in range(3):
                    await smart_set_title(bot, chat_id, f"{name} {random.choice(exonc_TEXTS)}")
                    await asyncio.sleep(0.03)
                await asyncio.sleep(0.05)
            except:
                await asyncio.sleep(0.2)
    for bot in bots:
        asyncio.create_task(worker(bot))
    await update.message.reply_text("⚡ [ZIXU CORE] CyberFast NC started")

@only_sudo
async def exoncgodspeed_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("Usage: -cybergod <text>")
    name = " ".join(context.args)
    chat_id = update.effective_chat.id
    state.exonc_active[chat_id] = True
    async def worker(bot):
        while state.exonc_active.get(chat_id):
            try:
                for _ in range(5):
                    s1, s2 = random.choice(exonc_TEXTS), random.choice(exonc_TEXTS)
                    await smart_set_title(bot, chat_id, f"{s1} {name} {s2}")
                    await asyncio.sleep(0.01)
                await asyncio.sleep(0.05)
            except:
                await asyncio.sleep(0.2)
    for bot in bots:
        asyncio.create_task(worker(bot))
    await update.message.reply_text("👑 [ZIXU CORE] CyberGod NC activated!")

@only_sudo
async def stopnc_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.nc_active.pop(update.effective_chat.id, None)
    await update.message.reply_text("⏹ [ZIXU CORE] Title shifter halted")

@only_sudo
async def stopexonc_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.exonc_active.pop(update.effective_chat.id, None)
    await update.message.reply_text("⏹ [ZIXU CORE] Cyber NC halted")

@only_sudo
async def stopncbaap_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.ncbaap_active.pop(update.effective_chat.id, None)
    await update.message.reply_text("⏹ [ZIXU CORE] ZIXU NC halted")

# ==================== LOCK, WIPE & REACTIONS ====================
@only_sudo
async def targetslide_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        return await update.message.reply_text("❌ Reply to a user. Usage: -lockreply [reply]")
    state.slide_targets.add(update.message.reply_to_message.from_user.id)
    await update.message.reply_text("🎯 [ZIXU CORE] Lockreply target added")

@only_sudo
async def stopslide_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.slide_targets.clear()
    await update.message.reply_text("✅ [ZIXU CORE] Lockreply targets cleared")

@only_sudo
async def slidespam_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        return await update.message.reply_text("❌ Reply to a user. Usage: -swarmreply [reply]")
    state.slidespam_targets.add(update.message.reply_to_message.from_user.id)
    await update.message.reply_text("🎯 [ZIXU CORE] Swarmreply target added")

@only_sudo
async def stopslidespam_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.slidespam_targets.clear()
    await update.message.reply_text("✅ [ZIXU CORE] Swarmreply targets cleared")

@only_sudo
async def targetdelete_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        return await update.message.reply_text("❌ Reply to a user. Usage: -autowipe [reply]")
    state.delete_targets.add(update.message.reply_to_message.from_user.id)
    await update.message.reply_text("🎯 [ZIXU CORE] Autowipe target added")

@only_sudo
async def stoptargetdelete_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.delete_targets.clear()
    await update.message.reply_text("✅ [ZIXU CORE] Autowipe targets cleared")

@only_sudo
async def cleartargets_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.slide_targets.clear()
    state.slidespam_targets.clear()
    state.delete_targets.clear()
    await update.message.reply_text("✅ [ZIXU CORE] All target locks reset")

@only_sudo
async def slay_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        return await update.message.reply_text("❌ Reply to a message. Usage: -execute [reply]")
    msg_id = update.message.reply_to_message.message_id
    chat_id = update.effective_chat.id
    if chat_id in state.slay_active:
        return await update.message.reply_text("⚠️ Execute already active, use -stopexecute")
    state.slay_active[chat_id] = msg_id
    await update.message.reply_text("🗡️ [ZIXU CORE] Execute sequence started")
    async def worker(bot):
        while chat_id in state.slay_active:
            await smart_send(bot, chat_id, random.choice(SLIDE_TEXTS), reply_to_message_id=msg_id)
            await asyncio.sleep(0.5)
    for bot in bots:
        asyncio.create_task(worker(bot))

@only_sudo
async def stopslay_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.slay_active.pop(update.effective_chat.id, None)
    await update.message.reply_text("✅ [ZIXU CORE] Execute sequence stopped")

@only_sudo
async def emojispam_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("Usage: -autoreact <emoji>")
    state.active_reactions[update.effective_chat.id] = context.args[0]
    await update.message.reply_text(f"✅ [ZIXU CORE] Auto-react started: {context.args[0]}")

@only_sudo
async def stopemojispam_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.active_reactions.pop(update.effective_chat.id, None)
    await update.message.reply_text("✅ [ZIXU CORE] Auto-react stopped")

# ==================== PFP & MEDIA LOOP ====================
@only_sudo
async def savepfp_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message or not update.message.reply_to_message.photo:
        return await update.message.reply_text("❌ Reply to a photo. Usage: -grabpfp [reply]")
    photo = update.message.reply_to_message.photo[-1]
    file = await context.bot.get_file(photo.file_id)
    token = str(context.bot.token)
    if token not in state.pfp_images:
        state.pfp_images[token] = []
    path = f"{PFP_FOLDER}/pfp_{len(state.pfp_images[token])}.jpg"
    await file.download_to_drive(path)
    state.pfp_images[token].append(path)
    await update.message.reply_text(f"✅ [ZIXU CORE] PFP grabbed ({len(state.pfp_images[token])})")

@only_sudo
async def startpfp_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    token = str(context.bot.token)
    if not state.pfp_images.get(token):
        return await update.message.reply_text("❌ No PFPs grabbed yet. Use -grabpfp first")
    state.pfp_active[token] = True
    await update.message.reply_text("✅ [ZIXU CORE] PFP cycle started")
    async def worker():
        while state.pfp_active.get(token):
            path = random.choice(state.pfp_images[token])
            try:
                with open(path, "rb") as f:
                    await context.bot.set_chat_photo(OWNER_ID, f)
                await asyncio.sleep(state.pfp_speed)
            except:
                await asyncio.sleep(2)
    asyncio.create_task(worker())

@only_sudo
async def stoppfp_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.pfp_active[str(context.bot.token)] = False
    await update.message.reply_text("✅ [ZIXU CORE] PFP cycle halted")

@only_sudo
async def savephoto_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message or not update.message.reply_to_message.photo:
        return await update.message.reply_text("❌ Reply to a photo. Usage: -grabpic / -grabchatpfp [reply]")
    photo = update.message.reply_to_message.photo[-1]
    file = await context.bot.get_file(photo.file_id)
    data = await file.download_as_bytearray()
    chat_id = update.effective_chat.id
    if chat_id not in state.chat_photos:
        state.chat_photos[chat_id] = []
    state.chat_photos[chat_id].append(data)
    await update.message.reply_text(f"✅ [ZIXU CORE] Chat photo grabbed ({len(state.chat_photos[chat_id])})")

savegrouppfp_cmd = savephoto_cmd

@only_sudo
async def startphoto_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not state.chat_photos.get(chat_id):
        return await update.message.reply_text("❌ No chat photos grabbed yet. Use -grabpic first")
    state.photo_loop_active[chat_id] = True
    await update.message.reply_text("✅ [ZIXU CORE] Chat photo cycle started")
    async def worker():
        while state.photo_loop_active.get(chat_id):
            data = random.choice(state.chat_photos[chat_id])
            try:
                await context.bot.set_chat_photo(chat_id, photo=BytesIO(data))
                await asyncio.sleep(state.pfp_speed)
            except:
                await asyncio.sleep(2)
    asyncio.create_task(worker())

startgrouppfp_cmd = startphoto_cmd

@only_sudo
async def stopphoto_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.photo_loop_active.pop(update.effective_chat.id, None)
    await update.message.reply_text("✅ [ZIXU CORE] Chat photo cycle halted")

stopgrouppfp_cmd = stopphoto_cmd

# ==================== STICKERS ====================
@only_sudo
async def newsticker_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message or not update.message.reply_to_message.sticker:
        return await update.message.reply_text("❌ Reply to a sticker. Usage: -grabpack [reply]")
    chat_id = update.effective_chat.id
    sid = update.message.reply_to_message.sticker.file_id
    if chat_id not in state.stickers:
        state.stickers[chat_id] = []
    state.stickers[chat_id].append(sid)
    state.save_stickers()
    await update.message.reply_text(f"✅ [ZIXU CORE] Sticker grabbed (total {len(state.stickers[chat_id])})")

@only_sudo
async def multisticker_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("Usage: -packburst <count>")
    try:
        count = min(int(context.args[0]), 100)
    except:
        return await update.message.reply_text("❌ Invalid count. Usage: -packburst <count>")
    chat_id = update.effective_chat.id
    if not state.stickers.get(chat_id):
        return await update.message.reply_text("❌ No stickers grabbed. Use -grabpack first")
    await update.message.reply_text(f"🎭 [ZIXU CORE] Bursting {count} stickers")
    async def worker(bot):
        for _ in range(count):
            sid = random.choice(state.stickers[chat_id])
            try:
                await bot.send_sticker(chat_id, sid)
                await asyncio.sleep(0.1)
            except:
                pass
    await asyncio.gather(*[worker(bot) for bot in bots])

@only_sudo
async def startstickers_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not state.stickers.get(chat_id):
        return await update.message.reply_text("❌ No stickers grabbed. Use -grabpack first")
    state.sticker_spam_active[chat_id] = True
    await update.message.reply_text("✅ [ZIXU CORE] Sticker loop started")
    async def worker(bot):
        while state.sticker_spam_active.get(chat_id):
            sid = random.choice(state.stickers[chat_id])
            try:
                await bot.send_sticker(chat_id, sid)
                await asyncio.sleep(0.5)
            except:
                await asyncio.sleep(1)
    for bot in bots:
        asyncio.create_task(worker(bot))

@only_sudo
async def stopstickers_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.sticker_spam_active.pop(update.effective_chat.id, None)
    await update.message.reply_text("✅ [ZIXU CORE] Sticker loop halted")

# ==================== VOICE FEATURES ====================
async def generate_tempest_voice(text, voice_id):
    url = "https://api.tempest.gg/v1/audio/speech"
    headers = {"Authorization": f"Bearer {TEMPEST_API_KEY}", "Content-Type": "application/json"}
    data = {"model": "tts-1", "voice": voice_id, "input": text}
    try:
        resp = requests.post(url, json=data, headers=headers, timeout=10)
        if resp.status_code == 200:
            return BytesIO(resp.content)
    except:
        pass
    return None

@only_sudo
async def animevn_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        voice_list = "\n".join([f"{k}. {v['name']} - {v['description']}" for k, v in VOICE_CHARACTERS.items()])
        return await update.message.reply_text(
            f"🎭 ZIXU CORE Voices:\n{voice_list}\nUsage: -charvoice <char_num> <text>"
        )
    try:
        char_num, text = int(context.args[0]), " ".join(context.args[1:])
    except:
        return await update.message.reply_text("❌ Invalid input. Usage: -charvoice <1-10> <text>")
    if char_num not in VOICE_CHARACTERS:
        return await update.message.reply_text("❌ Invalid character number (1-10)")
    char = VOICE_CHARACTERS[char_num]
    await update.message.reply_text(f"🎤 [ZIXU CORE] Generating {char['name']} voice...")
    audio = await generate_tempest_voice(text, char["voice_id"])
    if audio:
        await context.bot.send_voice(update.effective_chat.id, audio, caption=f"{char['name']}: {text}")
    else:
        tts = gTTS(text=text, lang='hi')
        buf = BytesIO()
        tts.write_to_fp(buf)
        buf.seek(0)
        await context.bot.send_voice(update.effective_chat.id, buf, caption=f"{char['name']} (fallback): {text}")

@only_sudo
async def tempest_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("Usage: -deepvn <text>")
    text = " ".join(context.args)
    audio = await generate_tempest_voice(text, VOICE_CHARACTERS[1]["voice_id"])
    if audio:
        await context.bot.send_voice(update.effective_chat.id, audio, caption=f"ZIXU DeepVN: {text}")
    else:
        await update.message.reply_text("❌ [ZIXU CORE] DeepVN synthesis failed")

@only_sudo
async def clonevn_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message or not update.message.reply_to_message.voice:
        return await update.message.reply_text("❌ Reply to a voice message. Usage: -copyvoice <name>")
    if not context.args:
        return await update.message.reply_text("Usage: -copyvoice <name>")
    name = " ".join(context.args)
    state.voice_clones[name] = update.message.reply_to_message.voice.file_id
    state.save_voice_clones()
    await update.message.reply_text(f"✅ [ZIXU CORE] Voice cloned as: {name}")

@only_sudo
async def clonedvn_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        return await update.message.reply_text("Usage: -speakclone <name> <text>")
    name, text = context.args[0], " ".join(context.args[1:])
    if name not in state.voice_clones:
        return await update.message.reply_text(f"❌ No clone named {name}")
    tts = gTTS(text=text, lang='hi')
    buf = BytesIO()
    tts.write_to_fp(buf)
    buf.seek(0)
    await context.bot.send_voice(update.effective_chat.id, buf, caption=f"Cloned {name}: {text}")

@only_sudo
async def voices_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if state.voice_clones:
        await update.message.reply_text("🎤 [ZIXU CORE] Cloned voices:\n" + "\n".join(state.voice_clones.keys()))
    else:
        await update.message.reply_text("No cloned voices saved")

# ==================== GROUP & LOCKDOWN MANAGEMENT ====================
@only_sudo
async def addgroup_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.raid_groups.add(update.effective_chat.id)
    state.save_groups()
    await update.message.reply_text(f"✅ [ZIXU CORE] Chat linked (total {len(state.raid_groups)})")

@only_sudo
async def removegroup_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.raid_groups.discard(update.effective_chat.id)
    state.save_groups()
    await update.message.reply_text("✅ [ZIXU CORE] Chat unlinked")

@only_sudo
async def listgroups_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not state.raid_groups:
        return await update.message.reply_text("❌ No linked chats")
    await update.message.reply_text("📋 [ZIXU CORE] Linked chats:\n" + "\n".join(f"• {gid}" for gid in state.raid_groups))

@only_sudo
async def raidall_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        return await update.message.reply_text("Usage: -globalblitz <count> <text>")
    try:
        count, text = min(int(context.args[0]), 100), " ".join(context.args[1:])
    except:
        return await update.message.reply_text("❌ Invalid count. Usage: -globalblitz <count> <text>")
    if not state.raid_groups:
        return await update.message.reply_text("❌ No linked chats. Use -linkchat first")
    await update.message.reply_text(f"💥 [ZIXU CORE] Global blitzing {len(state.raid_groups)} linked chats")
    async def worker(gid, bot):
        for _ in range(count):
            if not await smart_send(bot, gid, text):
                break
            await asyncio.sleep(state.spam_delay)
    for gid in state.raid_groups:
        for bot in bots:
            asyncio.create_task(worker(gid, bot))

# ==================== LOCKDOWN (FREEZE) ====================
freeze_active: Dict[int, str] = {}
freeze_banned_bots: Dict[int, set] = {}

@only_sudo
async def freeze_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    title = " ".join(context.args) if context.args else (await context.bot.get_chat(chat_id)).title or "ZIXU CORE LOCKDOWN"
    freeze_active[chat_id] = title
    freeze_banned_bots[chat_id] = set()
    await context.bot.set_chat_title(chat_id, title)
    await update.message.reply_text(f"🧊 [ZIXU CORE] LOCKDOWN activated with title: {title}")
    our_bot_ids = {bot.id for bot in bots}
    async def worker(bot):
        while freeze_active.get(chat_id) == title:
            try:
                chat = await bot.get_chat(chat_id)
                if chat.title != title:
                    await bot.set_chat_title(chat_id, title)
                admins = await bot.get_chat_administrators(chat_id)
                for admin in admins:
                    user = admin.user
                    if user.is_bot and user.id not in our_bot_ids and user.id not in freeze_banned_bots.get(chat_id, set()):
                        try:
                            await bot.ban_chat_member(chat_id, user.id)
                            freeze_banned_bots[chat_id].add(user.id)
                        except:
                            pass
                await asyncio.sleep(0.3)
            except:
                await asyncio.sleep(1)
    for bot in bots:
        asyncio.create_task(worker(bot))

async def freeze_message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    chat_id = update.effective_chat.id
    if chat_id not in freeze_active:
        return
    user = update.message.from_user
    if user.is_bot:
        our_bot_ids = {bot.id for bot in bots}
        if user.id not in our_bot_ids:
            try:
                await update.message.delete()
            except:
                pass
            if user.id not in freeze_banned_bots.get(chat_id, set()):
                for bot in bots:
                    try:
                        await bot.ban_chat_member(chat_id, user.id)
                        freeze_banned_bots[chat_id].add(user.id)
                        break
                    except:
                        continue

@only_sudo
async def unfreeze_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    freeze_active.pop(update.effective_chat.id, None)
    freeze_banned_bots.pop(update.effective_chat.id, None)
    await update.message.reply_text("🔓 [ZIXU CORE] LOCKDOWN deactivated")

# ==================== ZIXU GODMODE ====================
@only_sudo
async def ayugodmode_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("Usage: -zixugod <text>")
    base = " ".join(context.args)
    chat_id = update.effective_chat.id
    if state.ayugodmode_active.get(chat_id):
        return await update.message.reply_text("⚠️ ZIXU Godmode already active, use -stopzixugod")
    state.ayugodmode_active[chat_id] = True
    await update.message.reply_text(f"🔥 [ZIXU CORE] GODMODE ON\nNC + Blitz at 0.1s speed\nText: {base}")

    async def nc_worker(bot):
        idx = 0
        while state.ayugodmode_active.get(chat_id):
            try:
                e = HEART_EMOJIS[idx % len(HEART_EMOJIS)]
                await smart_set_title(bot, chat_id, f"{base} ᴛʜᴇʀɪ ᴍᴀᴀ ᴄʜᴜᴅᴀɪ ({e})")
                idx += 1
                await asyncio.sleep(0.1)
            except Exception:
                await asyncio.sleep(0.3)

    async def spam_worker(bot):
        while state.ayugodmode_active.get(chat_id):
            text = random.choice(SPAM_TEXTS).replace("<target>", base)
            if not await smart_send(bot, chat_id, text):
                await asyncio.sleep(0.5)
            await asyncio.sleep(0.1)

    for bot in bots:
        asyncio.create_task(nc_worker(bot))
        asyncio.create_task(spam_worker(bot))

@only_sudo
async def stopayugodmode_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state.ayugodmode_active.pop(update.effective_chat.id, None)
    await update.message.reply_text("✅ [ZIXU CORE] Godmode stopped")

# ==================== EXTRA & SQUAD COMMANDS ====================
@only_sudo
async def wordbomb_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("Usage: -charstorm <word>")
    word = " ".join(context.args)
    chat_id = update.effective_chat.id
    async def worker(bot):
        for ch in word:
            await smart_send(bot, chat_id, ch)
            await asyncio.sleep(0.1)
    await asyncio.gather(*[worker(bot) for bot in bots])
    await update.message.reply_text("💣 [ZIXU CORE] Charstorm completed")

@only_sudo
async def gameover_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        name = update.message.reply_to_message.from_user.first_name
    elif context.args:
        name = " ".join(context.args)
    else:
        name = "USER"
    chat_id = update.effective_chat.id
    if chat_id in state.stickers and state.stickers[chat_id]:
        for bot in bots:
            try:
                await bot.send_sticker(chat_id, random.choice(state.stickers[chat_id]))
                break
            except:
                continue
    else:
        await update.message.reply_text("🎮 [ZIXU CORE] FATALITY STICKER (no sticker saved)")
    now = datetime.now()
    await update.message.reply_text(
        f"FATALITY ~ {name.upper()} AB BHAW NHI MILE GA !!\n{now.strftime('%H:%M:%S')} {now.strftime('%Y-%m-%d')}"
    )

@only_sudo
async def countdown_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("Usage: -timerbomb <sec>")
    try:
        n = min(int(context.args[0]), 100)
    except:
        return await update.message.reply_text("❌ Invalid seconds. Usage: -timerbomb <sec>")
    msg = await update.message.reply_text(f"⏳ {n}")
    for i in range(n, -1, -1):
        await msg.edit_text(f"⏳ **{i}**" if i > 0 else "💥 ZIXU CORE DETONATED!", parse_mode=ParseMode.MARKDOWN)
        await asyncio.sleep(1)

@only_sudo
async def mentionspam_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message or not context.args:
        return await update.message.reply_text("❌ Reply to a user and provide count. Usage: -pingflood <n> [reply]")
    try:
        count = min(int(context.args[0]), 200)
    except:
        return await update.message.reply_text("❌ Invalid count. Usage: -pingflood <n> [reply]")
    user = update.message.reply_to_message.from_user
    chat_id = update.effective_chat.id
    mention = f"[{user.first_name}](tg://user?id={user.id})"
    await update.message.reply_text(f"📣 [ZIXU CORE] Pingflooding {count}x")
    async def worker(bot):
        for _ in range(count):
            if not await smart_send(bot, chat_id, mention, parse_mode=ParseMode.MARKDOWN):
                break
            await asyncio.sleep(state.spam_delay)
    await asyncio.gather(*[worker(bot) for bot in bots])

@only_sudo
async def personalraid_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message or not context.args:
        return await update.message.reply_text("❌ Reply to a user and provide count. Usage: -soloblitz <n> [reply]")
    try:
        count = min(int(context.args[0]), 200)
    except:
        return await update.message.reply_text("❌ Invalid count. Usage: -soloblitz <n> [reply]")
    user = update.message.reply_to_message.from_user
    chat_id = update.effective_chat.id
    await update.message.reply_text(f"💀 [ZIXU CORE] Soloblitzing {user.first_name}")
    async def worker(bot):
        for _ in range(count):
            text = random.choice(PERSONAL_TEXTS).format(name=user.first_name)
            if not await smart_send(bot, chat_id, text):
                break
            await asyncio.sleep(state.spam_delay)
    await asyncio.gather(*[worker(bot) for bot in bots])

@only_sudo
async def summon_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    missing = []
    for bot, uname_with_at in zip(bots, bot_usernames):
        uname = uname_with_at.lstrip('@')
        try:
            member = await bot.get_chat_member(chat_id, bot.id)
            if member.status in ['left', 'kicked']:
                missing.append(uname)
        except Exception:
            missing.append(uname)
    if not missing:
        return await update.message.reply_text("✅ [ZIXU CORE] All squad bots are already in this chat!")
    links = [f"• @{uname}: [Click to deploy](https://t.me/{uname}?startgroup=add)" for uname in missing]
    await update.message.reply_text(
        "🤖 **ZIXU CORE — Deploy Squad**\n\nClick each link below to deploy missing bots (admin required):\n\n" + "\n".join(links),
        parse_mode="Markdown",
        disable_web_page_preview=True,
    )

@only_sudo
async def missingbot_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    missing = []
    for bot in bots:
        try:
            me = await bot.get_me()
            member = await bot.get_chat_member(chat_id, me.id)
            if member.status in ['left', 'kicked']:
                missing.append(f"@{me.username} (ID: {me.id})")
        except Exception:
            me = await bot.get_me()
            missing.append(f"@{me.username} (ID: {me.id})")
    if missing:
        await update.message.reply_text("❌ [ZIXU CORE] Missing squad bots:\n" + "\n".join(missing))
    else:
        await update.message.reply_text("✅ [ZIXU CORE] All configured squad bots are present in this chat!")

@only_sudo
async def leave_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    try:
        await update.message.reply_text("👋 [ZIXU CORE] All squad bots are vanishing from this chat.")
    except:
        pass
    await asyncio.gather(*[bot.leave_chat(chat_id) for bot in bots], return_exceptions=True)

# ==================== STOP ALL (KILLALL) ====================
@only_sudo
async def stopall_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    state.nc_active.pop(chat_id, None)
    state.exonc_active.pop(chat_id, None)
    state.ncbaap_active.pop(chat_id, None)
    state.iraid_active.pop(chat_id, None)
    state.ayugodmode_active.pop(chat_id, None)
    state.slay_active.pop(chat_id, None)
    state.active_reactions.pop(chat_id, None)
    state.sticker_spam_active.pop(chat_id, None)
    state.photo_loop_active.pop(chat_id, None)
    state.grouppfp_active.pop(chat_id, None)
    state.slide_targets.clear()
    state.slidespam_targets.clear()
    state.delete_targets.clear()
    await update.message.reply_text("🛑 [ZIXU CORE] ALL OPERATIONS TERMINATED FOR THIS CHAT")

# ==================== AUTO REPLY HANDLER ====================
async def auto_replies(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.from_user:
        return
    uid = update.message.from_user.id
    chat_id = update.message.chat_id
    state.known_chats.add(chat_id)
    state.known_users.add(uid)

    if chat_id in state.active_reactions:
        emoji = state.active_reactions[chat_id]
        try:
            bot = random.choice(bots)
            await bot.set_message_reaction(
                chat_id=chat_id,
                message_id=update.message.message_id,
                reaction=[{"type": "emoji", "emoji": emoji}],
                is_big=False,
            )
        except:
            pass

    if uid in state.slide_targets:
        for t in RAID_TEXTS[:3]:
            await update.message.reply_text(t)
            await asyncio.sleep(0.1)

    if uid in state.slidespam_targets:
        for t in RAID_TEXTS:
            await update.message.reply_text(t)
            await asyncio.sleep(0.05)

    if uid in state.delete_targets:
        try:
            await update.message.delete()
        except:
            pass

# ==================== BOT SETUP ====================
def create_app(token: str):
    app = Application.builder().token(token).build()
    commands = {
        # System & Info
        "awake": start_cmd,
        "menu": help_cmd,
        "pulse": ping_cmd,
        "runtime": uptime_cmd,
        "stats": status_cmd,
        "uid": myid_cmd,
        "pace": delay_cmd,
        # Admin & Staff
        "addmod": beta_cmd,
        "delmod": delsudo_cmd,
        "modlist": listsudo_cmd,
        "shield": safe_cmd,
        "unshield": unsafe_cmd,
        # Flood & Blitz
        "flood": spam_cmd,
        "rush": swipe_cmd,
        "blitz": iraid_cmd,
        "stopblitz": stopiraid_cmd,
        # Title Shifters (NC)
        "blazenc": firenc_cmd,
        "aquanc": waternc_cmd,
        "magmanc": lavanc_cmd,
        "demonnc": hellnc_cmd,
        "glyphnc": symbolnc_cmd,
        "nationnc": flagnc_cmd,
        "globenc": conemo_cmd,
        "clashnc": revofavnc_cmd,
        "lunarnc": ncmoon_cmd,
        "toxicnc": alrnc_cmd,
        "heartnc": lovenc_cmd,
        "cybernc": exonc_cmd,
        "cyberfast": exoncfast_cmd,
        "cybergod": exoncgodspeed_cmd,
        "zixunc": ncbaap_cmd,
        "haltnc": stopnc_cmd,
        "haltcyber": stopexonc_cmd,
        "haltzixunc": stopncbaap_cmd,
        # Lock, Wipe & Reactions
        "lockreply": targetslide_cmd,
        "unlockreply": stopslide_cmd,
        "swarmreply": slidespam_cmd,
        "stopswarm": stopslidespam_cmd,
        "autowipe": targetdelete_cmd,
        "stopwipe": stoptargetdelete_cmd,
        "resetlocks": cleartargets_cmd,
        "execute": slay_cmd,
        "stopexecute": stopslay_cmd,
        "autoreact": emojispam_cmd,
        "stopreact": stopemojispam_cmd,
        # Media & PFP Loop
        "grabpfp": savepfp_cmd,
        "cyclepfp": startpfp_cmd,
        "haltpfp": stoppfp_cmd,
        "grabpic": savephoto_cmd,
        "cyclepic": startphoto_cmd,
        "haltpic": stopphoto_cmd,
        "grabchatpfp": savegrouppfp_cmd,
        "cyclechatpfp": startgrouppfp_cmd,
        "haltchatpfp": stopgrouppfp_cmd,
        # Stickers & Voice
        "grabpack": newsticker_cmd,
        "packburst": multisticker_cmd,
        "packloop": startstickers_cmd,
        "haltpack": stopstickers_cmd,
        "charvoice": animevn_cmd,
        "deepvn": tempest_cmd,
        "copyvoice": clonevn_cmd,
        "speakclone": clonedvn_cmd,
        "voicelist": voices_cmd,
        "fatality": gameover_cmd,
        # Group & Lockdown
        "linkchat": addgroup_cmd,
        "unlinkchat": removegroup_cmd,
        "chatlist": listgroups_cmd,
        "globalblitz": raidall_cmd,
        "lockdown": freeze_cmd,
        "unlockdown": unfreeze_cmd,
        # Godmode & Extras
        "zixugod": ayugodmode_cmd,
        "stopzixugod": stopayugodmode_cmd,
        "charstorm": wordbomb_cmd,
        "timerbomb": countdown_cmd,
        "pingflood": mentionspam_cmd,
        "soloblitz": personalraid_cmd,
        # Promote & Squad Management
        "crown": promote_cmd,
        "uncrown": demote_cmd,
        "crownbots": promoteallbots_cmd,
        "crownall": promoteall_cmd,
        "deploy": summon_cmd,
        "scanbots": missingbot_cmd,
        "vanish": leave_cmd,
        "killall": stopall_cmd,
    }
    for prefix in ["-", "/"]:
        for cmd, handler in commands.items():
            app.add_handler(PrefixHandler(prefix, cmd, handler))
    app.add_handler(CallbackQueryHandler(menu_callback, pattern="^menu_"))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, freeze_message_handler), group=0)
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, auto_replies), group=1)
    return app

async def run_bots():
    global apps, bots, bot_usernames
    apps.clear()
    bots.clear()
    bot_usernames.clear()
    print(f"\n{'='*60}\n⚔️  ZIXU CORE — MULTI-BOT ENGINE (Optimized + Godmode Active)\n{'='*60}\n")
    for idx, token in enumerate(BOT_TOKENS, 1):
        if token and token.strip():
            try:
                app = create_app(token)
                await app.initialize()
                await app.start()
                await app.updater.start_polling(drop_pending_updates=True)
                me = await app.bot.get_me()
                print(f"✅ [ZIXU CORE] Node #{idx}: @{me.username}")
                apps.append(app)
                bots.append(app.bot)
                bot_usernames.append("@" + me.username)
            except Exception as e:
                print(f"❌ [ZIXU CORE] Node #{idx} failed: {e}")
    print(f"\n✅ {len(bots)} ZIXU CORE BOTS ACTIVE\n💡 Type -menu or /menu in any chat!\n")
    await asyncio.Event().wait()

if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING, format='%(asctime)s - %(levelname)s - %(message)s')
    print("🚀 ZIXU CORE STARTING...\n⚠️  Press Ctrl+C to stop\n")
    try:
        asyncio.run(run_bots())
    except KeyboardInterrupt:
        print("\n✅ ZIXU CORE stopped!")
