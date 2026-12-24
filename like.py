import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import requests
import random
import threading
import datetime
import time
import os
import re
import html
import math
import shutil
import tempfile
import io
import platform
from concurrent.futures import ThreadPoolExecutor, wait
from flask import Flask
import json
import sqlite3
import base64
import zlib
from urllib.parse import urlparse

# ==========================================
# 🔐 CONFIGURATION
# ==========================================

BOT_TOKEN = os.environ.get("BOT_TOKEN", "enter").strip()
if not BOT_TOKEN or BOT_TOKEN == "AAPNE BOT TOKEN NAHI DALE HAI":
    raise RuntimeError("Set your NEW Telegram bot token in BOT_TOKEN before starting the bot.")
ADMIN_USER_ID = 8571568765
SECOND_ADMIN_USER_ID = 8571568765
REQUIRED_CHANNEL = "sunilfflikes"
REQUIRED_GROUP_ID = int(os.environ.get("REQUIRED_GROUP_ID", "8571568765"))
MANUAL_LIKE_API = "enter"
AUTO_LIKE_API = "enter"
API_KEY = os.environ.get("LIKE_API_KEY", "enter").strip()
SELF_BOT_URL = os.environ.get("SELF_BOT_URL", "").strip()

ADMIN_IDS = {ADMIN_USER_ID, SECOND_ADMIN_USER_ID} - {0}
http_session = requests.Session()
def is_admin(user_id):
    return user_id is not None and user_id in ADMIN_IDS
bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")
PROCESS_START_TIME = time.monotonic()
LIKE_API_KEY = API_KEY

# ==========================================
# 🎨 PREMIUM EMOJI MAPPING
# ==========================================
_EMOJI_MAP_B64 = "eJyNVUtuHDkMvUqgdRb8i8xVEi/sru4bZDWYu+fJLnWXhJnB2HChYDwWRb6P/mq/fh+pB57394/249vP5mIkxiIaKuWG9/b924p7+/yHdPKvEsMrVWfr5s49qNoLMcF2+wSHpKQLibNXsSZFeyHeZqsbno+s8/sahFMVO3WxHqptx71dz3jI82Ck7L0zOll1pd523FJ4p/tXoXZl48T5hKOKMtqOWwuTzo7mklaJdWQIxls7DtxciORZ0tHDsltmpAXatRdi6XI7zuNZdNcSKYvsperedtzsEvbr9+NOj3m8cnL8SWIZCcLajjsLufq1UCQqw6qkMJqDkLbj1oUcfG6yKvGrXDnelbTtuJU7pudalBINnc3CyLLtuDmj61kCXWF9aqgLY46ntIBYuzzel7WwJymFdE2H1Hq1f0afHfXx7MhdxZVwvIRv8iTiE7FydzvFrMGgOgKck4Jitbbj1sKwpyaJZTAIJasTU9txi32OsukCidQYbiOIhX21z8CtvqPjyp1ESIAOZ6K247YZ36dhh+tgA42xWtFsO24trGMK2yW0mAz2Kwcrbcc9C+/j7F3ncig7yGcGe9qTX76buLWQYxZKJUQcSYiZ6Je4m7iT9Hin1UrwzGA9EZHJ6Np23OoI89fmHjNskRJlCE/8wPrYdvuvmlXDdDtH4JFueMAxPbzTurSBmyNUXUdQ485gVjMR9fjONPULt9J0l68MJ6gC9wPyQCrUOVdTD9yqqBtPozE8SuSKrKPgS3BN3NrRnsKojtsEUk6kVvq2qIFb+VXEEjodYxqTJcoQKrCtlyiY69d1/Xvl+vGDr7RM+DzLx8e5JdKhC9gm4Ifwi9P/31dWumeijitm6NQ8YCywvtG9J+rtPu08RofcECGB4CGttuM2O58qhT0gCcyRPQvhaNJ23BYg/sy6GMmq6G2By3sPENy/f/8BLa8zYA=="
_BUTTON_MAP_B64 = "eJyFzk9Lw0AQBfCvMu7Zw+zu/PUmphQEuyE2ikfBFQslKQEVEb+7SQNePczp/XhvvsN108DdBvYFnkrfwbYrfRuuIDBpikKmZ CZGIu7hEsJ937al269ClLOn5CSmnjPzIsrjbtOtOTkjz5csoxopLfnteBjg5u15GOrxzFISNyH35Ohzo+Af207j++kfVF8u4KFOh9cv2I2f63BSnFWcF5mjCp5fb+rHcTzVaSGCmC2iRkTJkYUzhZ9fAlU/Ug=="

def _get_emoji_map():
    if not hasattr(_get_emoji_map, "cache"):
        data = zlib.decompress(base64.b64decode(_EMOJI_MAP_B64))
        _get_emoji_map.cache = json.loads(data.decode('utf-8'))
    return _get_emoji_map.cache

def _get_button_map():
    if not hasattr(_get_button_map, "cache"):
        data = zlib.decompress(base64.b64decode(_BUTTON_MAP_B64))
        _get_button_map.cache = json.loads(data.decode('utf-8'))
    return _get_button_map.cache

def convert_normal_emojis_to_premium(text: str) -> str:
    if not text:
        return text
    emoji_map = _get_emoji_map()
    for emoji_char in sorted(emoji_map.keys(), key=len, reverse=True):
        if emoji_char in text:
            eid, fallback = emoji_map[emoji_char]
            tag = f'<tg-emoji emoji-id="{eid}">{fallback}</tg-emoji>'
            text = text.replace(emoji_char, tag)
    return text

def strip_emojis(text: str) -> str:
    if not text:
        return text
    return re.sub(r"[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF]+", "", text).strip()


def make_premium_button(text: str, callback_data: str = None, url: str = None, icon_id: str = None):
    clean_text = strip_emojis(text)
    kwargs = {"text": clean_text}
    if callback_data:
        kwargs["callback_data"] = callback_data
    if url:
        kwargs["url"] = url
    if icon_id:
        kwargs["icon_custom_emoji_id"] = icon_id
    return InlineKeyboardButton(**kwargs)


def is_valid_api_url(value):
    try:
        parsed = urlparse(value.strip())
        return parsed.scheme in ("http", "https") and bool(parsed.netloc) and not any(c.isspace() for c in value)
    except Exception:
        return False


def safe_int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError, OverflowError):
        try:
            return int(float(value))
        except (TypeError, ValueError, OverflowError):
            return default

# ==========================================
# 💾 PERSISTENT SQLITE DATABASE
# ==========================================
# Keep this file on a persistent disk/volume on hosting. SQLite is durable,
# but an ephemeral hosting filesystem can still be erased by the provider.
DB_FILE = os.environ.get("DATABASE_PATH", "bot_database.sqlite3")
LEGACY_JSON_DB = os.environ.get("LEGACY_DATABASE_PATH", "bot_database.json")
db_lock = threading.RLock()
GLOBAL_LIMIT = 30
stats_lock = threading.Lock()
REGIONS = ["IND", "BR", "US", "NA", "SAC", "BD", "RU"]

def now_india():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30)))

def get_current_day_str():
    now = now_india()
    effective_date = now - datetime.timedelta(days=1) if now.hour < 4 else now
    return effective_date.strftime("%Y-%m-%d")

def _default_db_data():
    return {
        "autolike_list": {},
        "allowed_groups": [],
        "user_custom_limits": {},
        "global_limit": 30,
        "manual_like_api": "https://likebot2-seven.vercel.app",
        "auto_like_api": "https://likebot2-seven.vercel.app",
        "users": [],
        "daily_stats": {
            "date": get_current_day_str(),
            "total_likes_used": 0,
            "user_success_logs": {}
        }
    }

def _normalize_db_data(data):
    defaults = _default_db_data()
    if not isinstance(data, dict):
        data = {}
    for key, value in defaults.items():
        if key not in data:
            data[key] = value
    if not isinstance(data.get("daily_stats"), dict):
        data["daily_stats"] = defaults["daily_stats"]
    if not isinstance(data.get("autolike_list"), dict):
        data["autolike_list"] = {}
    if not isinstance(data.get("allowed_groups"), list):
        data["allowed_groups"] = []
    if not isinstance(data.get("user_custom_limits"), dict):
        data["user_custom_limits"] = {}
    if not isinstance(data.get("users"), list):
        data["users"] = []
    if not is_valid_api_url(str(data.get("manual_like_api", ""))):
        data["manual_like_api"] = defaults["manual_like_api"]
    if not is_valid_api_url(str(data.get("auto_like_api", ""))):
        data["auto_like_api"] = defaults["auto_like_api"]
    if not isinstance(data.get("banned_users"), dict):
        data["banned_users"] = {}
    if not isinstance(data.get("video_list"), list):
        data["video_list"] = []
    if data["daily_stats"].get("date") != get_current_day_str():
        data["daily_stats"] = defaults["daily_stats"]
    return data

def _connect_db():
    folder = os.path.dirname(os.path.abspath(DB_FILE))
    os.makedirs(folder, exist_ok=True)
    conn = sqlite3.connect(DB_FILE, timeout=30)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=FULL")
    conn.execute("CREATE TABLE IF NOT EXISTS bot_state (id INTEGER PRIMARY KEY CHECK (id = 1), data TEXT NOT NULL)")
    return conn

def load_db():
    with db_lock:
        conn = None
        try:
            conn = _connect_db()
            row = conn.execute("SELECT data FROM bot_state WHERE id=1").fetchone()
            if row is None:
                data = None
                # One-time migration from the previous JSON database.
                if os.path.isfile(LEGACY_JSON_DB):
                    try:
                        with open(LEGACY_JSON_DB, "r", encoding="utf-8") as old_file:
                            data = json.load(old_file)
                        print(f"Migrating old JSON database: {LEGACY_JSON_DB}")
                    except Exception as migration_error:
                        print(f"Legacy database migration warning: {migration_error}")
                data = _normalize_db_data(data if data is not None else _default_db_data())
                conn.execute("INSERT OR REPLACE INTO bot_state (id, data) VALUES (1, ?)", (json.dumps(data, ensure_ascii=False),))
                conn.commit()
                return data
            return _normalize_db_data(json.loads(row[0]))
        except Exception as exc:
            print(f"DB LOAD ERROR: {exc}")
            return _default_db_data()
        finally:
            if conn is not None:
                conn.close()

def save_db(data):
    with db_lock:
        conn = None
        try:
            safe_data = _normalize_db_data(data)
            conn = _connect_db()
            conn.execute("INSERT OR REPLACE INTO bot_state (id, data) VALUES (1, ?)", (json.dumps(safe_data, ensure_ascii=False),))
            conn.commit()
        except Exception as exc:
            print(f"DB SAVE ERROR: {exc}")
        finally:
            if conn is not None:
                conn.close()


def is_user_banned(user_id):
    """Return whether a Telegram user ID is currently banned."""
    try:
        db = load_db()
        banned = db.get("banned_users", {})
        return str(user_id) in banned
    except Exception as exc:
        print(f"BAN CHECK ERROR: {exc}")
        return False


def get_target_user_id(message):
    """Get target Telegram ID from a replied-to message or /command <id>."""
    if message.reply_to_message and message.reply_to_message.from_user:
        return int(message.reply_to_message.from_user.id)
    parts = (message.text or "").split()
    if len(parts) >= 2 and parts[1].isdigit():
        return int(parts[1])
    return None


# Register these guards before other message handlers so banned users cannot
# access commands, text, media, or other message-based bot features.
@bot.message_handler(
    func=lambda message: bool(message.from_user and is_user_banned(message.from_user.id)),
    content_types=['text', 'photo', 'video', 'document', 'audio', 'voice',
                   'sticker', 'animation', 'video_note', 'contact', 'location',
                   'venue', 'poll', 'dice']
)
def block_banned_user_messages(message):
    bot.reply_to(
        message,
        "⛔ <b>You are banned from using this bot.</b>\n"
        "If you think this is a mistake, contact :- @SunilKumarShakya"
    )


@bot.callback_query_handler(func=lambda call: bool(call.from_user and is_user_banned(call.from_user.id)))
def block_banned_user_callbacks(call):
    try:
        bot.answer_callback_query(call.id, "⛔ You are banned from using this bot.", show_alert=True)
    except Exception:
        pass


_init_db = load_db()
# Restore API endpoints saved by /setlikeapi and /setautoapi.
MANUAL_LIKE_API = _init_db.get("manual_like_api", MANUAL_LIKE_API)
AUTO_LIKE_API = _init_db.get("auto_like_api", AUTO_LIKE_API)
ALLOWED_GROUPS = _init_db.get("allowed_groups", [])
user_custom_limits = _init_db.get("user_custom_limits", {})
GLOBAL_LIMIT = int(_init_db.get("global_limit", GLOBAL_LIMIT))
users = set(_init_db.get("users", []))
total_likes_used = _init_db.get("daily_stats", {}).get("total_likes_used", 0)
user_success_logs = _init_db.get("daily_stats", {}).get("user_success_logs", {})

# ==========================================
# 🌐 FLASK & KEEP-ALIVE
# ==========================================
app = Flask(__name__)

@app.route('/')
def index():
    return "Bot is alive and running smoothly!"

def run_flask():
    """Start Flask once. Avoid an endless restart loop when the port is occupied."""
    requested_port = int(os.environ.get("PORT", "8080"))
    try:
        app.run(
            host="0.0.0.0",
            port=requested_port,
            threaded=True,
            use_reloader=False,
            debug=False,
        )
    except OSError as exc:
        # On local Termux runs without a hosting-provided PORT, use an available
        # port rather than repeatedly crashing on the default 8080 port.
        if "PORT" not in os.environ and getattr(exc, "errno", None) in (48, 98, 10048):
            import socket
            with socket.socket() as sock:
                sock.bind(("0.0.0.0", 0))
                fallback_port = sock.getsockname()[1]
            print(f"⚠️ Port {requested_port} is busy; starting Flask on {fallback_port} instead.")
            app.run(host="0.0.0.0", port=fallback_port, threaded=True,
                    use_reloader=False, debug=False)
        else:
            print(f"⚠️ Flask could not start on port {requested_port}: {exc}")

def keep_alive_pinger():
    while True:
        time.sleep(300)
        urls_to_ping = [
            
            SELF_BOT_URL.rstrip('/'),
            MANUAL_LIKE_API.rstrip('/'),
            AUTO_LIKE_API.rstrip('/')
        ]
        for url in set(urls_to_ping):
            if url and "http" in url and "your-app-name" not in url:
                try:
                    http_session.get(url, timeout=10)
                except Exception:
                    pass

def make_request(url):
    for attempt in range(3):
        try:
            res = http_session.get(url, timeout=60)
            if res.status_code in (500, 502, 503, 504) and attempt < 2:
                time.sleep(3)
                continue
            return res
        except requests.exceptions.Timeout:
            if attempt < 2:
                continue
            return "TIMEOUT"
        except Exception:
            if attempt < 2:
                time.sleep(2)
                continue
            return None
    return None

def reset_api_caches():
    apis = set([MANUAL_LIKE_API.rstrip('/'), AUTO_LIKE_API.rstrip('/')])
    for api_base in apis:
        try:
            http_session.get(f"{api_base}/reset-cache?key={LIKE_API_KEY}", timeout=15)
        except Exception:
            pass

def record_successful_like(user_str_id, day_str):
    """Persist global and per-user successful-like counters immediately."""
    global total_likes_used, user_success_logs

    with stats_lock:
        db = load_db()
        stats = db.setdefault("daily_stats", {})
        if stats.get("date") != day_str:
            stats = {
                "date": day_str,
                "total_likes_used": 0,
                "user_success_logs": {}
            }

        logs = stats.setdefault("user_success_logs", {})
        user_log = logs.get(user_str_id, {})
        current_usage = (
            int(user_log.get("count", 0))
            if user_log.get("date") == day_str else 0
        )
        current_usage += 1
        logs[user_str_id] = {"date": day_str, "count": current_usage}

        stats["date"] = day_str
        stats["total_likes_used"] = int(stats.get("total_likes_used", 0)) + 1
        stats["user_success_logs"] = logs
        db["daily_stats"] = stats
        save_db(db)

        total_likes_used = stats["total_likes_used"]
        user_success_logs = logs
        return current_usage


def get_remaining_likes():
    db = load_db()
    used = db["daily_stats"].get("total_likes_used", 0)
    return max(0, GLOBAL_LIMIT - used)

@bot.message_handler(content_types=['video'])
def auto_save_video(message):
    if is_admin(message.from_user.id):
        fid = message.video.file_id
        db = load_db()
        vids = db.get("video_list", [])
        if fid not in vids:
            vids.append(fid)
            db["video_list"] = vids
            save_db(db)
            bot.reply_to(message, f"✅ <b>Video Saved to Random List!</b>\n🎬 Total Videos: <b>{len(vids)}</b>\n\nManage: /listvideos | /delvideo 1")
        else:
            bot.reply_to(message, "⚠️ Yeh video pehle se list mein saved hai!")

@bot.message_handler(commands=['listvideos'])
def handle_listvideos(message):
    if not is_admin(message.from_user.id):
        return
    vids = load_db().get("video_list", [])
    if not vids:
        return bot.reply_to(message, "📭 Abhi koi video saved nahi hai! Bot ko koi bhi video bhejein, woh apne aap save ho jayega.")
    text = f"🎬 <b>Saved Videos ({len(vids)}):</b>\n\n"
    for idx, v in enumerate(vids, start=1):
        text += f"<b>{idx}.</b> <code>{v[:25]}...</code>\n"
    text += "\n🗑 Delete karne ke liye: <code>/delvideo 1</code>"
    bot.reply_to(message, text)

@bot.message_handler(commands=['delvideo'])
def handle_delvideo(message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.split()
    if len(parts) != 2 or not parts[1].isdigit():
        return bot.reply_to(message, "Usage: /delvideo <number> (e.g. /delvideo 1)")
    idx = int(parts[1]) - 1
    db = load_db()
    vids = db.get("video_list", [])
    if 0 <= idx < len(vids):
        vids.pop(idx)
        db["video_list"] = vids
        save_db(db)
        bot.reply_to(message, f"🗑 Video #{idx + 1} delete ho gaya! Baaki videos: <b>{len(vids)}</b>")
    else:
        bot.reply_to(message, "❌ Galat video number!")

VIDEO_LIST = []

def get_video_candidates():
    """Return unique saved and built-in Telegram video file IDs in random order."""
    try:
        db = load_db()
        saved_videos = db.get("video_list", [])
        if not isinstance(saved_videos, list):
            saved_videos = []
    except Exception as db_error:
        print(f"Video list load error: {db_error}")
        saved_videos = []

    candidates = []
    seen = set()
    for video_id in VIDEO_LIST + saved_videos:
        if isinstance(video_id, str):
            video_id = video_id.strip()
            if video_id and video_id not in seen:
                seen.add(video_id)
                candidates.append(video_id)

    random.shuffle(candidates)
    return candidates


def get_random_video():
    candidates = get_video_candidates()
    if not candidates:
        raise RuntimeError("No Telegram videos are configured. Send a video to the bot as admin first.")
    return candidates[0]

# ==========================================
# 🎮 MANUAL LIKEBOT COMMANDS
# ==========================================

@bot.message_handler(commands=['start'])
def handle_start(message):
    start_text = "⚠️ Start message could not be loaded."
    try:
        user_id = message.from_user.id

        if user_id not in users:
            users.add(user_id)
            db = load_db()
            db["users"] = list(users)
            save_db(db)

        # Show the Telegram username when available; otherwise use the user's ID.
        telegram_username = (
            f"@{message.from_user.username}"
            if message.from_user.username
            else f"@{user_id}"
        )

        start_text = (
            "╭━━━━━━━━━━━━━━━⚡\n"
            "│🐾 𝗦ᴜɴɪʟ Fʀᴇᴇ Lɪᴋᴇ 20+\n"
            "│━━━━━━━━━━━━━━━❈\n"
            "│🦸‍♂️ 𝐃єvlσpєr = @SunilKumarShakya\n"
            "│━━━━━━━━━━━━━━━❊\n"
            f"│👤 uꜱᴇʀɴᴀᴍᴇ: {html.escape(telegram_username)}\n"
            f"│🆔 uꜱᴇʀ ɪᴅ: <code>{user_id}</code>\n"
            "│\n"
            "│⚙️ 𝗨ꜱᴇ ᴄᴏᴍᴍᴀɴᴅ :\n"
            "│🧙‍♂️ /like ind [uid]\n"
            "│\n"
            "│📝 𝐄xᴀᴍᴩʟᴇ :\n"
            "│☺️ /like ind 1234567890\n"
            "╰━━━━━━━━━━━━━━━⚡"
        )

        caption = convert_normal_emojis_to_premium(start_text)

        # Try every configured Telegram file_id. A stale/invalid ID will not
        # prevent another saved video from being sent.
        video_errors = []
        for video_id in get_video_candidates():
            try:
                bot.send_video(
                    message.chat.id,
                    video_id,
                    caption=caption,
                    parse_mode="HTML",
                    reply_to_message_id=message.message_id,
                    supports_streaming=True
                )
                return
            except Exception as video_error:
                video_errors.append(f"{video_id[:18]}: {video_error}")
                print(f"/start video send failed: {video_error}")

        if not video_errors:
            print("/start video send skipped: no configured video IDs found.")
        else:
            print("/start: all configured videos failed; sending text fallback.")

        # Keep /start usable even if every stored video_id is invalid.
        bot.send_message(
            message.chat.id,
            caption,
            parse_mode="HTML",
            reply_to_message_id=message.message_id
        )
    except Exception as e:
        print(f"Start Error: {type(e).__name__}: {e}")
        try:
            bot.reply_to(
                message,
                convert_normal_emojis_to_premium(start_text),
                parse_mode="HTML"
            )
        except Exception as fallback_error:
            print(f"/start text fallback failed: {fallback_error}")

@bot.message_handler(commands=['like'])
def handle_like(message):
    global total_likes_used

    user_id = message.from_user.id
    user_str_id = str(user_id)
    current_day = get_current_day_str()

    if message.chat.type in ("group", "supergroup") and message.chat.id not in ALLOWED_GROUPS:
        bot.reply_to(message, "🔐 This group is not approved to use the bot. Please contact the admin.")
        return

    if not is_admin(user_id):
        user_daily_limit = user_custom_limits.get(user_str_id, 1)
        user_log = user_success_logs.get(user_str_id, {})
        current_usage = user_log.get("count", 0) if user_log.get("date") == current_day else 0
        if current_usage >= user_daily_limit:
            bot.reply_to(
                message,
                f"🚫 <b>Dᴀɪʟʏ Lɪᴍɪᴛ Rᴇᴀᴄʜᴇᴅ!</b>\n"
                f"Yᴏᴜ ʜᴀᴠᴇ ᴜꜱᴇᴅ <b>{current_usage}/{user_daily_limit}</b>\n"
                "Pʟᴇᴀꜱᴇ ᴛʀʏ ᴀɢᴀɪɴ ᴛᴏᴍᴏʀʀᴏᴡ ᴀꜰᴛᴇʀ <b>4:00 AM IST</b>."
            )
            return

    args = (message.text or "").split()
    if len(args) == 2:
        region, uid = "", args[1].strip()
    elif len(args) == 3:
        region, uid = args[1].upper(), args[2].strip()
        if region not in REGIONS:
            bot.reply_to(message, f"🗺️ Invalid region: <code>{html.escape(region)}</code>")
            return
    else:
        bot.reply_to(
            message,
            "<b>Iɴᴄᴏʀʀᴇᴄᴛ Fᴏʀᴍᴀᴛ!</b>\n"
            "Mᴀɴᴜᴀʟ: <code>/like &lt;region&gt; &lt;uid&gt;</code>\n"
            "Exᴀᴍᴩʟᴇ: <code>/like ind 1234567890</code>"
        )
        return
    if not uid.isdigit():
        bot.reply_to(message, "❌ UID must contain digits only.")
        return

    remaining = get_remaining_likes()
    if remaining <= 0 and not is_admin(user_id):
        bot.reply_to(message, "🚫 <b>Global limit reached!</b> Please try again later.")
        return

    try:
        processing_msg = bot.reply_to(
            message,
            "✦ <b>Lɪᴋᴇ Rᴇqᴜᴇꜱᴛ Pʀᴏᴄᴇꜱꜱɪɴɢ</b>\n"
            "⚡ <i>Connecting to like server...</i>\n"
            "▰▱▱▱▱▱▱▱▱▱ 5%"
        )
    except Exception as send_error:
        print(f"[Telegram processing-message error] {send_error}")
        return

    processing_stop = threading.Event()
    api_response_done = threading.Event()
    update_interval = 1.0  # 20% progress steps; reaches 99% in about 5 seconds
    status_phrases = [
        "⚡ <i>Connecting to like server...</i>",
        "🔍 <i>Checking player information...</i>",
        "🛡️ <i>Verifying UID and region...</i>",
        "🚀 <i>Sending like request...</i>",
        "📡 <i>Waiting for server response...</i>",
        "✨ <i>Finalizing your request...</i>",
    ]

    def make_progress_text(percent, phrase):
        percent = max(0, min(100, int(percent)))
        filled = min(10, percent // 10)
        bar = "▰" * filled + "▱" * (10 - filled)
        return (
            "✦ <b>Lɪᴋᴇ Rᴇqᴜᴇꜱᴛ Pʀᴏᴄᴇꜱꜱɪɴɢ</b>\n"
            f"{phrase}\n"
            f"{bar} {percent}%"
        )

    def animate_processing_message():
        percent = 0
        tick = 0
        while percent < 100 and not processing_stop.wait(update_interval):
            tick += 1
            if api_response_done.is_set():
                # Once the API has answered, finish the remaining progress in
                # 20% / 1-second steps. The result is shown only after 100%.
                percent = min(100, percent + 20)
            else:
                # While waiting for the API, stop at 99% and hold there.
                percent = min(99, percent + 20)
            phrase = (
                "✅ <i>API response received, completing...</i>"
                if api_response_done.is_set()
                else status_phrases[min(tick - 1, len(status_phrases) - 1)]
            )
            try:
                bot.edit_message_text(
                    make_progress_text(percent, phrase),
                    chat_id=message.chat.id,
                    message_id=processing_msg.message_id,
                    parse_mode="HTML"
                )
            except Exception as animation_error:
                print(f"[Telegram processing animation] {animation_error}")

    processing_thread = threading.Thread(
        target=animate_processing_message,
        name=f"like-processing-{message.message_id}",
        daemon=True
    )
    processing_thread.start()

    final_text = None
    status = ""
    try:
        from urllib.parse import urlencode
        params_data = {"uid": uid, "key": API_KEY}
        if region:
            params_data["region"] = region
        params = urlencode(params_data)
        url = f"{MANUAL_LIKE_API.rstrip('/')}/like?{params}"
        response = make_request(url)

        if response is None or response == "TIMEOUT":
            raise RuntimeError("Like API did not respond (request timeout/network error).")

        print(f"[Like API] HTTP {response.status_code}; body={response.text[:1500]}")
        if response.status_code != 200:
            raise RuntimeError(f"Like API returned HTTP {response.status_code}: {response.text[:500]}")

        try:
            result = response.json()
        except ValueError:
            raise RuntimeError(f"Like API returned invalid JSON: {response.text[:500]}")

        if not isinstance(result, dict):
            raise RuntimeError(f"Unexpected API response: {str(result)[:500]}")

        region = str(result.get("Region") or region or "Auto-detected")
        status = str(result.get("status", "")).strip()
        nickname = html.escape(str(result.get("PlayerNickname") or "N/A"))
        likes_given = result.get("LikesGivenByAPI", 0)

        if status == "1":
            current_usage = record_successful_like(user_str_id, current_day)
            if is_admin(user_id):
                limit_msg = "Unlimited (Admin)"
            else:
                user_daily_limit = user_custom_limits.get(user_str_id, 1)
                limit_msg = f"{current_usage}/{user_daily_limit}"

            final_text = (
                "✅ <b>Lɪᴋᴇꜱ Sᴇɴᴛ Sᴜᴄᴄᴇꜱꜱꜰᴜʟʟʏ!</b>\n\n"
                "━━━━━━━━━━━━━━━━━━\n"
                f"👤 <b>Pʟᴀʏᴇʀ Nᴀᴍᴇ:</b> {nickname}\n"
                f"🆔 <b>Pʟᴀʏᴇʀ Uɪᴅ:</b> <code>{html.escape(uid)}</code>\n"
                f"🌍 <b>Rᴇɢɪᴏɴ:</b> {html.escape(region)}\n"
                f"📊 <b>Pʟᴀʏᴇʀ Lᴇᴠᴇʟ:</b> {html.escape(str(result.get('Level', result.get('PlayerLevel', 'N/A'))))}\n"
                f"📉 <b>Bᴇꜰᴏʀᴇ Lɪᴋᴇꜱ:</b> {html.escape(str(result.get('LikesbeforeCommand', 'N/A')))}\n"
                f"📈 <b>Aꜰᴛᴇʀ Lɪᴋᴇꜱ:</b> {html.escape(str(result.get('LikesafterCommand', 'N/A')))}\n"
                f"🧙‍♂️ <b>Lɪᴋᴇꜱ Gɪᴠᴇɴ:</b> {html.escape(str(likes_given))}\n"
                f"🎟️ <b>Dᴀɪʟʏ Uꜱᴀɢᴇ:</b> {html.escape(limit_msg)}\n"
                "━━━━━━━━━━━━━━━━━━"
            )
        elif status == "2":
            current_likes = (
                result.get("LikesafterCommand")
                or result.get("CurrentLikes")
                or result.get("current_likes")
                or result.get("Likes")
                or result.get("likes")
                or "N/A"
            )
            final_text = (
                "⚠️ <b>Lɪᴋᴇꜱ Aʟʀᴇᴀᴅʏ Sᴇɴᴛ Tᴏᴅᴀʏ</b>\n"
                f"👤 <b>Pʟᴀʏᴇʀ:</b> {nickname}\n"
                f"🆔 <b>UID:</b> <code>{html.escape(uid)}</code>\n"
                f"📊 <b>Cᴜʀʀᴇɴᴛ Lɪᴋᴇꜱ:</b> {html.escape(str(current_likes))}\n"
                "Aᴀᴩᴋᴏ ᴀᴀᴊ ᴋᴇ ʟɪᴋᴇꜱ ᴍɪʟ ᴄʜᴜᴋᴇ ʜᴀɪ."
            )
        else:
            api_message = html.escape(str(
                result.get("message") or result.get("msg") or result.get("error")
                or "Player not found or API returned an unknown status."
            ))
            final_text = (
                "❌ <b>Like request was not successful.</b>\n"
                f"👤 <b>Player:</b> {nickname}\n"
                f"🆔 <b>UID:</b> <code>{html.escape(uid)}</code>\n"
                f"ℹ️ <b>API response:</b> {api_message}\n"
                f"<code>status={html.escape(status or 'missing')}</code>"
            )

    except Exception as e:
        print(f"[Like command error] {type(e).__name__}: {e}")
        final_text = (
            "⚠️ <b>Could not complete the like request.</b>\n"
            f"ℹ️ {html.escape(str(e)[:700])}"
        )

    finally:
        # The API request and response parsing have now finished (success or
        # failure). Let the progress animation reach 100% before showing result.
        api_response_done.set()
        processing_thread.join()
        processing_stop.set()
        try:
            bot.edit_message_text(
                make_progress_text(100, "✅ <i>Request completed!</i>"),
                chat_id=message.chat.id,
                message_id=processing_msg.message_id,
                parse_mode="HTML"
            )
        except Exception as completion_error:
            print(f"[Telegram processing completion edit error] {completion_error}")

    if status == "1":
        try:
            bot.send_video(
                message.chat.id,
                get_random_video(),
                caption=convert_normal_emojis_to_premium(final_text),
                parse_mode="HTML",
                reply_to_message_id=message.message_id
            )
            # Success result is already shown in the video caption.
            # Remove the old processing message to avoid sending the same
            # success result twice.
            try:
                bot.delete_message(
                    chat_id=message.chat.id,
                    message_id=processing_msg.message_id
                )
            except Exception as delete_error:
                print(f"[Telegram processing-message delete error] {delete_error}")
        except Exception as send_error:
            print(f"[Telegram success-video send error] {send_error}")
            try:
                bot.edit_message_text(
                    final_text,
                    chat_id=message.chat.id,
                    message_id=processing_msg.message_id,
                    parse_mode="HTML"
                )
            except Exception as edit_error:
                print(f"[Telegram fallback edit error] {edit_error}")
    else:
        try:
            bot.edit_message_text(
                final_text,
                chat_id=message.chat.id,
                message_id=processing_msg.message_id,
                parse_mode="HTML"
            )
        except Exception as edit_error:
            print(f"[Telegram final-message edit error] {edit_error}")
            try:
                bot.send_message(
                    message.chat.id,
                    final_text,
                    parse_mode="HTML",
                    reply_to_message_id=message.message_id
                )
            except Exception as send_error:
                print(f"[Telegram final-send error] {send_error}")


@bot.message_handler(commands=["remain"])
def handle_remain(message):
    if message.chat.id not in ALLOWED_GROUPS:
        deny_text = "🔐 This group is not approved to use the bot.\nPlease contact: @SunilKumarShakya"
        deny_text = convert_normal_emojis_to_premium(deny_text)
        bot.reply_to(message, deny_text)
        return
    remaining = get_remaining_likes()
    reply_text = f"📊 <b>Remaining Requests: {remaining}/{GLOBAL_LIMIT}</b>"
    reply_text = convert_normal_emojis_to_premium(reply_text)
    bot.reply_to(message, reply_text)

@bot.message_handler(commands=['getid'])
def get_chat_id(message):
    if is_admin(message.from_user.id):
        bot.reply_to(message, f"🆔 This chat's ID is: `{message.chat.id}`", parse_mode="Markdown")

@bot.message_handler(commands=['broadcast'])
def handle_broadcast(message):
    if not is_admin(message.from_user.id):
        deny_text = "🚫 <b>Access Denied! This command is for the admin only.</b>"
        deny_text = convert_normal_emojis_to_premium(deny_text)
        bot.reply_to(message, deny_text)
        return
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        err_text = "❓ <b>Incorrect format!</b>\nCorrect usage: <code>/broadcast &lt;message&gt;</code>"
        err_text = convert_normal_emojis_to_premium(err_text)
        bot.reply_to(message, err_text)
        return
    broadcast_message = html.escape(args[1])
    broadcast_message = convert_normal_emojis_to_premium(broadcast_message)
    target_chats = set(ALLOWED_GROUPS).union(users)
    if not target_chats:
        bot.reply_to(message, "📭 No users or groups to broadcast to.")
        return
    success_count = 0
    fail_count = 0
    status_msg = bot.reply_to(message, convert_normal_emojis_to_premium(f"📢 <b>Broadcast started...</b>\nSending to {len(target_chats)} chats."))
    for chat_id in target_chats:
        try:
            bot.send_message(chat_id, broadcast_message)
            success_count += 1
        except Exception as e:
            fail_count += 1
        time.sleep(0.1)
    final_report = (
        f"🏁 <b>Broadcast Finished!</b>\n\n"
        f"✅ Sent successfully: {success_count}\n"
        f"❌ Failed to send: {fail_count}"
    )
    final_report = convert_normal_emojis_to_premium(final_report)
    bot.edit_message_text(final_report, message.chat.id, status_msg.message_id)

@bot.message_handler(commands=["uselimit"])
def handle_set_user_limit(message):
    if not is_admin(message.from_user.id):
        deny_text = "🚫 <b>Access Denied! This command is for the admin only.</b>"
        deny_text = convert_normal_emojis_to_premium(deny_text)
        bot.reply_to(message, deny_text)
        return
    args = message.text.split()
    if len(args) != 3:
        err_text = "❓ <b>Incorrect format!</b>\nCorrect usage: <code>/uselimit {user_id} {uses}</code>\nExample: <code>/uselimit 123456789 2</code>"
        err_text = convert_normal_emojis_to_premium(err_text)
        bot.reply_to(message, err_text)
        return
    try:
        target_user_id = str(args[1])
        if not target_user_id.isdigit():
            return bot.reply_to(message, "❌ User ID must contain digits only.")
        new_limit = int(args[2])
        if new_limit < 0:
            return bot.reply_to(message, "❌ Limit cannot be negative.")
        user_custom_limits[target_user_id] = new_limit
        db = load_db()
        db["user_custom_limits"] = user_custom_limits
        save_db(db)
        reply_text = f"✅ <b>Limit Updated!</b>\n\nUser ID: <code>{target_user_id}</code>\nNew Daily Limit: <b>{new_limit}</b> likes per day."
        reply_text = convert_normal_emojis_to_premium(reply_text)
        bot.reply_to(message, reply_text)
    except ValueError:
        bot.reply_to(message, "❌ <b>Error:</b> User ID and Limit must be numbers.")

@bot.message_handler(commands=["setlimit", "approve", "disapprove", "listgroups"])
def handle_admin_commands(message):
    if not is_admin(message.from_user.id):
        deny_text = "🚫 <b>Access Denied! This command is for the admin only.</b>"
        deny_text = convert_normal_emojis_to_premium(deny_text)
        bot.reply_to(message, deny_text)
        return
    command, *args = message.text.split()
    usage_text = ""
    if command == "/approve" and not args: usage_text = "/approve <group_id>"
    elif command == "/disapprove" and not args: usage_text = "/disapprove <group_id>"
    elif command == "/setlimit" and not args: usage_text = "/setlimit <number>"
    if usage_text:
        bot.reply_to(message, f"❓ Incorrect format!\nCorrect usage: `{usage_text}`", parse_mode="Markdown")
        return
    try:
        if command == "/approve":
            group_id = int(args[0])
            if group_id in ALLOWED_GROUPS:
                bot.reply_to(message, "👍 This group is already approved.")
            else:
                ALLOWED_GROUPS.append(group_id)
                db = load_db(); db["allowed_groups"] = ALLOWED_GROUPS; save_db(db)
                bot.reply_to(message, f"✅ Group Approved!\nID: `{group_id}`", parse_mode="Markdown")
        elif command == "/disapprove":
            group_id = int(args[0])
            if group_id in ALLOWED_GROUPS:
                ALLOWED_GROUPS.remove(group_id)
                db = load_db(); db["allowed_groups"] = ALLOWED_GROUPS; save_db(db)
                bot.reply_to(message, f"❌ Group Disapproved!\nID: `{group_id}`", parse_mode="Markdown")
            else:
                bot.reply_to(message, "🤷‍♂️ This group is not in the approved list.")
        elif command == "/listgroups":
            if not ALLOWED_GROUPS:
                bot.reply_to(message, "📭 No groups are currently approved.")
            else:
                text = "✅ Approved Group IDs:\n" + "\n".join([f"- `{gid}`" for gid in ALLOWED_GROUPS])
                bot.reply_to(message, text, parse_mode="Markdown")
        elif command == "/setlimit":
            global GLOBAL_LIMIT
            new_limit = int(args[0])
            if new_limit < 0: raise ValueError("Limit cannot be negative")
            GLOBAL_LIMIT = new_limit
            db = load_db(); db["global_limit"] = GLOBAL_LIMIT; save_db(db)
            reply_text = f"✅ Global limit is now set to {GLOBAL_LIMIT}."
            reply_text = convert_normal_emojis_to_premium(reply_text)
            bot.reply_to(message, reply_text)
    except (ValueError, IndexError):
        bot.reply_to(message, "⚙️ Invalid command format or ID.")
    except Exception as e:
        bot.reply_to(message, f"⚙️ An error occurred: {html.escape(str(e))}", parse_mode="HTML")

# ==========================================
# 🆕 API SETTER COMMANDS
# ==========================================
@bot.message_handler(commands=["setlikeapi"])
def handle_setlikeapi(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "🚫 <b>Access Denied! This command is for the admin only.</b>")
        return
    args = message.text.split(maxsplit=1)
    if len(args) != 2:
        bot.reply_to(message, "❓ <b>Usage:</b> <code>/setlikeapi {api_url}</code>")
        return
    global MANUAL_LIKE_API
    candidate = args[1].strip().rstrip("/")
    if not is_valid_api_url(candidate):
        return bot.reply_to(message, "❌ Invalid API URL. Use a valid http/https URL.")
    db = load_db()
    db["manual_like_api"] = candidate
    save_db(db)
    MANUAL_LIKE_API = candidate
    reply_text = f"✅ <b>Manual Like API Updated & Saved!</b>\nNew URL: <code>{html.escape(MANUAL_LIKE_API)}</code>\n\n♻️ This URL will remain active after bot restart."
    reply_text = convert_normal_emojis_to_premium(reply_text)
    bot.reply_to(message, reply_text)

@bot.message_handler(commands=["setautoapi"])
def handle_setautoapi(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "🚫 <b>Access Denied! This command is for the admin only.</b>")
        return
    args = message.text.split(maxsplit=1)
    if len(args) != 2:
        bot.reply_to(message, "❓ <b>Usage:</b> <code>/setautoapi {api_url}</code>")
        return
    global AUTO_LIKE_API
    candidate = args[1].strip().rstrip("/")
    if not is_valid_api_url(candidate):
        return bot.reply_to(message, "❌ Invalid API URL. Use a valid http/https URL.")
    db = load_db()
    db["auto_like_api"] = candidate
    save_db(db)
    AUTO_LIKE_API = candidate
    reply_text = f"✅ <b>Auto Like API Updated & Saved!</b>\nNew URL: <code>{html.escape(AUTO_LIKE_API)}</code>\n\n♻️ This URL will remain active after bot restart."
    reply_text = convert_normal_emojis_to_premium(reply_text)
    bot.reply_to(message, reply_text)

# ==========================================
# 🚀 AUTOLIKE COMMANDS
# ==========================================

def get_autolike_days_left(expiry_dt, reference_time=None):
    """Count future 4:00 AM AutoLike runs remaining after the current day's run."""
    reference_time = reference_time or now_india()
    remaining = (expiry_dt.date() - reference_time.date()).days
    if reference_time.time() >= datetime.time(4, 0):
        remaining -= 1
    return max(0, remaining)


@bot.message_handler(commands=["autolike"])
def handle_autolike(message):
    if not is_admin(message.from_user.id):
        return

    parts = (message.text or "").split()
    if len(parts) == 3:
        _, uid, days_text = parts
        region = ""
    elif len(parts) == 4:
        _, raw_region, uid, days_text = parts
        region = raw_region.upper()
        if region not in REGIONS:
            return bot.reply_to(message, f"❌ Allowed regions: {', '.join(REGIONS)}")
    else:
        return bot.reply_to(
            message,
            "Auto region: /autolike {uid} {days}\n"
            "Manual region: /autolike {region} {uid} {days}\n"
            "Example: /autolike 123456789 7"
        )
    if not uid.isdigit():
        return bot.reply_to(message, "❌ UID must contain digits only.")
    try:
        days = int(days_text)
    except ValueError:
        return bot.reply_to(message, "❌ Days must be a whole number.")
    if days < 1 or days > 3650:
        return bot.reply_to(message, "❌ Days must be between 1 and 3650.")

    added_at = now_india()
    # Expire at 4:00 AM after the selected number of calendar days.
    # A 1-day entry added on Dec 1 expires on Dec 2 at 4:00 AM IST.
    expires_at = (added_at + datetime.timedelta(days=days)).replace(
        hour=4, minute=0, second=0, microsecond=0
    )
    db = load_db()
    db.setdefault("autolike_list", {})
    db["autolike_list"][uid] = {
        "region": region,
        "days_left": days,
        "total_likes": 0,
        "added_at": added_at.isoformat(),
        "expires_at": expires_at.isoformat(),
        "expiry_date": expires_at.strftime("%Y-%m-%d"),
        "nickname": "N/A"
    }
    save_db(db)

    reply = (
        "💸 <b>Aᴅᴅᴇᴅ Tᴏ Aᴜᴛᴏʟɪᴋᴇ</b>\n"
        "🪪  Pʟᴀʏᴇʀ: <b>Checking player...</b>\n"
        f"🆔 Uɪᴅ: <code>{html.escape(uid)}</code>\n"
        f"🌍 Rᴇɢɪᴏɴ: <b>{region}</b>\n"
        f"⏳ Vᴀʟɪᴅ ꜰᴏʀ: <b>{days} days</b>\n"
        f"📅 Exᴩɪʀᴇꜱ: <b>{expires_at.strftime('%d-%m-%Y %I:%M %p')} IST</b>\n\n"
        "🚀 <i>Sᴇɴᴅɪɴɢ Tᴏᴅᴀʏ'ꜱ Lɪᴋᴇ Nᴏᴡ...</i>"
    )
    confirmation = bot.reply_to(
        message, convert_normal_emojis_to_premium(reply), parse_mode="HTML"
    )
    threading.Thread(
        target=send_single_autolike,
        args=(uid, confirmation.chat.id, confirmation.message_id),
        daemon=True
    ).start()


def format_player_limit_message(result, uid, region=None):
    """Return a readable notice when today's player limit is reached."""
    nickname = html.escape(str(result.get("PlayerNickname") or "N/A"))

    current_likes = "N/A"
    for key in ("LikesafterCommand", "CurrentLikes", "current_likes", "Likes", "likes"):
        value = result.get(key)
        if value is not None and str(value).strip():
            current_likes = value
            break

    region_line = f"\n🌍 <b>Region:</b> {html.escape(str(region))}" if region else ""
    return (
        "⚠️ <b>Pʟᴀʏᴇʀ Lɪᴍɪᴛ Rᴇᴀᴄʜᴇᴅ</b> ⚠️\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"👤 <b>Pʟᴀʏᴇʀ:</b> {nickname}\n"
        f"🆔 <b>Uɪᴅ:</b> <code>{html.escape(str(uid))}</code>\n"
        f"📊 <b>Cᴜʀʀᴇɴᴛ Lɪᴋᴇꜱ:</b> {html.escape(str(current_likes))}"
        f"{region_line}\n\n"
        "ℹ️ Aᴀᴩᴋᴏ ᴀᴀᴊ ᴋᴇ ᴍᴀxɪᴍᴜᴍ ʟɪᴋᴇꜱ ᴍɪʟ ᴄʜᴜᴋᴇ ʜᴀɪ.\n"
        "━━━━━━━━━━━━━━━━━━"
    )
def send_single_autolike(uid, confirmation_chat_id=None, confirmation_message_id=None):
    """Send the first like immediately; do not reduce subscription days."""
    try:
        uid = str(uid)
        db = load_db()
        info = db.get("autolike_list", {}).get(uid)

        if not info:
            return

        region = info.get("region") or ""
        now = now_india()
        expiry_value = info.get("expires_at")

        if expiry_value:
            expiry_dt = datetime.datetime.fromisoformat(expiry_value)
            if expiry_dt.tzinfo is None:
                expiry_dt = expiry_dt.replace(tzinfo=now.tzinfo)

            days_left = get_autolike_days_left(expiry_dt, now)
        else:
            days_left = int(info.get("days_left", 0) or 0)

        if days_left <= 0:
            return

        from urllib.parse import urlencode
        params = {"uid": uid, "key": API_KEY}
        if region:
            params["region"] = region
        url = f"{AUTO_LIKE_API.rstrip('/')}/like?{urlencode(params)}"

        response = make_request(url)

        if response == "TIMEOUT" or response is None:
            bot.send_message(
                REQUIRED_GROUP_ID,
                f"❌ Immediate AutoLike failed for UID <code>{html.escape(uid)}</code>: API timeout/no response.",
                parse_mode="HTML"
            )
            return

        if response.status_code != 200:
            bot.send_message(
                REQUIRED_GROUP_ID,
                f"❌ Immediate AutoLike failed for UID <code>{html.escape(uid)}</code>: HTTP {response.status_code}.",
                parse_mode="HTML"
            )
            return

        try:
            result = response.json()
        except ValueError as exc:
            raise ValueError(f"API returned invalid JSON: {response.text[:300]}") from exc
        if not isinstance(result, dict):
            raise ValueError("API response was not a JSON object")

        region = str(result.get("Region") or region or "Auto-detected")
        status = str(result.get("status", "")).strip()
        nickname = str(result.get("PlayerNickname") or info.get("nickname", "N/A"))

        db = load_db()
        current = db.get("autolike_list", {}).get(uid)
        if current is None:
            return

        current["nickname"] = nickname
        current["days_left"] = days_left
        save_db(db)

        # Update the original /autolike confirmation with the API player name.
        if confirmation_chat_id is not None and confirmation_message_id is not None:
            expiry_label = (
                datetime.datetime.fromisoformat(info["expires_at"]).strftime("%d-%m-%Y %I:%M %p IST")
                if info.get("expires_at") else info.get("expiry_date", "N/A")
            )
            confirmation_text = (
                "💸 <b>Aᴅᴅᴇᴅ Tᴏ Aᴜᴛᴏʟɪᴋᴇ</b>\n"
                f"🪪  Pʟᴀʏᴇʀ: <b>{html.escape(nickname)}</b>\n"
                f"🆔 Uɪᴅ: <code>{html.escape(uid)}</code>\n"
                f"🌍 Rᴇɢɪᴏɴ: <b>{html.escape(str(region))}</b>\n"
                f"⏳ Vᴀʟɪᴅ ꜰᴏʀ: <b>{days_left} days</b>\n"
                f"📅 Exᴩɪʀᴇꜱ: <b>{html.escape(str(expiry_label))}</b>\n\n"
                "🚀 <i>Sᴇɴᴅɪɴɢ Tᴏᴅᴀʏ'ꜱ Lɪᴋᴇ Nᴏᴡ...</i>"
            )
            try:
                bot.edit_message_text(
                    convert_normal_emojis_to_premium(confirmation_text),
                    chat_id=confirmation_chat_id,
                    message_id=confirmation_message_id,
                    parse_mode="HTML"
                )
            except Exception as edit_error:
                print(f"AutoLike confirmation update error for UID {uid}: {edit_error}")

        if status == "1":
            likes_given = safe_int(result.get("LikesGivenByAPI", 0), 0)
            current["total_likes"] = (
                int(current.get("total_likes", 0) or 0) + likes_given
            )

            message_text = (
                "✅ <b>AᴜᴛᴏLɪᴋᴇ Sᴇɴᴅ Sᴜᴄᴄᴇꜱꜱꜰᴜʟʟʏ!</b>\n"
                "━━━━━━━━━━━━━━━━━━━\n"
                f"👤 <b>Pʟᴀʏᴇʀ:</b> {html.escape(nickname)}\n"
                f"🌍 <b>Rᴇɢɪᴏɴ:</b> {html.escape(str(region))}\n"
                f"🆔 <b>ᴜɪᴅ:</b> {html.escape(uid)}\n"
                f"❤️ <b>Bᴇꜰᴏʀᴇ:</b> {html.escape(str(result.get('LikesbeforeCommand', 'N/A')))}\n"
                f"💝 <b>Aꜰᴛᴇʀ:</b> {html.escape(str(result.get('LikesafterCommand', 'N/A')))}\n"
                f"🤖 <b>Lɪᴋᴇꜱ Gɪᴠᴇɴ:</b> {likes_given}\n"
                f"📊 <b>Tᴏᴛᴀʟ Lɪᴋᴇꜱ:</b> {current.get('total_likes', 0)}\n"
                f"⏳ <b>Dᴀʏꜱ Lᴇꜰᴛ:</b> {days_left}\n"
                f"💥 <b>Exᴩɪʀᴇ ᴅᴀᴛᴇ:</b> {html.escape(str(info.get('expiry_date', info.get('expires_at', 'N/A'))))}\n"
                "━━━━━━━━━━━━━━━━━━━"
            )

        elif status == "2":
            message_text = format_player_limit_message(result, uid, region)

        else:
            message_text = (
                "❌ <b>AutoLike API did not accept this UID.</b>\n"
                f"UID: <code>{html.escape(uid)}</code>\n"
                f"Response: <code>{html.escape(str(result)[:500])}</code>"
            )

        save_db(db)

        try:
            if status == "1":
                bot.send_video(
                    REQUIRED_GROUP_ID,
                    get_random_video(),
                    caption=convert_normal_emojis_to_premium(message_text),
                    parse_mode="HTML"
                )
            else:
                bot.send_message(
                    REQUIRED_GROUP_ID,
                    convert_normal_emojis_to_premium(message_text),
                    parse_mode="HTML"
                )
        except Exception:
            bot.send_message(
                REQUIRED_GROUP_ID,
                convert_normal_emojis_to_premium(message_text),
                parse_mode="HTML"
            )
    except Exception as exc:
        print(f"Immediate AutoLike error for {uid}: {exc}")
        try:
            bot.send_message(
                REQUIRED_GROUP_ID,
                f"❌ Immediate AutoLike error for UID "
                f"<code>{html.escape(str(uid))}</code>: "
                f"{html.escape(str(exc))}",
                parse_mode="HTML"
            )
        except Exception:
            pass

@bot.message_handler(commands=["remove"])
def handle_remove(message):
    if not is_admin(message.from_user.id):
        return bot.reply_to(message, "❌ <b>σnlч σwnєr cαn uѕє thíѕ cσmmαndѕ.</b>")
    args = message.text.split()
    if len(args) != 2:
        return bot.reply_to(message, "Usage: /remove {uid}")
    uid = args[1]
    db = load_db()
    if uid in db["autolike_list"]:
        del db["autolike_list"][uid]
        save_db(db)
        reply_text = f"🗑 UID {uid} removed successfully."
        reply_text = convert_normal_emojis_to_premium(reply_text)
        bot.reply_to(message, reply_text)
    else:
        bot.reply_to(message, f"❌ UID {uid} not found in database.")


@bot.message_handler(commands=["listuid"])
def handle_listuid(message):
    if not is_admin(message.from_user.id):
        return bot.reply_to(message, "❌ <b>σnlч σwnєr cαn uѕє thíѕ cσmmαndѕ.</b>")

    db = load_db()
    data = db.get("autolike_list", {})

    if not data:
        return bot.reply_to(message, "📭 <b>Database is empty.</b>")

    now = now_india()
    msg = f"📋 <b>AutoLike List (Total: {len(data)}):</b>\n"

    for uid, info in data.items():
        expiry_value = info.get("expires_at")

        if expiry_value:
            expiry_dt = datetime.datetime.fromisoformat(expiry_value)
            if expiry_dt.tzinfo is None:
                expiry_dt = expiry_dt.replace(tzinfo=now.tzinfo)

            days_left = get_autolike_days_left(expiry_dt, now)
            info["days_left"] = days_left
        else:
            days_left = int(info.get("days_left", 0) or 0)

        msg += (
            f"🆔 <code>{html.escape(str(uid))}</code> | "
            f"🌍 {html.escape(str(info.get('region', 'N/A')))} | "
            f"⏳ {days_left} days\n"
        )

    save_db(db)
    bot.reply_to(message, convert_normal_emojis_to_premium(msg), parse_mode="HTML")


@bot.message_handler(commands=["run"])
def handle_run(message):
    if not is_admin(message.from_user.id):
        return bot.reply_to(message, "❌ σnlч σwnєr.")

    threading.Thread(
        target=run_autolike_process,
        args=(True,),
        daemon=True
    ).start()

    bot.reply_to(message, "🚀 <b>AutoLike process started manually...</b>")


_autolike_process_lock = threading.Lock()

def run_autolike_process(manual=False):
    if not _autolike_process_lock.acquire(blocking=False):
        if manual:
            bot.send_message(REQUIRED_GROUP_ID, "⚠️ AutoLike process is already running.")
        return
    try:
        _run_autolike_process(manual)
    finally:
        _autolike_process_lock.release()

def _run_autolike_process(manual=False):
    db = load_db()
    autolike_data = db.get("autolike_list", {})

    if not autolike_data:
        if manual:
            bot.send_message(
                REQUIRED_GROUP_ID,
                "📭 <b>No UIDs found in AutoLike.</b>"
            )
        return

    if manual:
        bot.send_message(
            REQUIRED_GROUP_ID,
            "🚀 <b>AutoLike process started.</b>"
        )

    expired_uids = []

    for uid, info in list(autolike_data.items()):
        try:
            now = now_india()
            expiry_value = info.get("expires_at")

            if expiry_value:
                expiry_dt = datetime.datetime.fromisoformat(expiry_value)

                if expiry_dt.tzinfo is None:
                    expiry_dt = expiry_dt.replace(tzinfo=now.tzinfo)
            else:
                expiry_date = info.get("expiry_date")

                if expiry_date:
                    expiry_dt = datetime.datetime.strptime(
                        expiry_date, "%Y-%m-%d"
                    ).replace(hour=4, minute=0, tzinfo=now.tzinfo)

                    info["expires_at"] = expiry_dt.isoformat()
                else:
                    remaining = max(1, int(info.get("days_left", 1)))
                    expiry_dt = now + datetime.timedelta(days=remaining)
                    info["expires_at"] = expiry_dt.isoformat()
                    info["expiry_date"] = expiry_dt.strftime("%Y-%m-%d")

            if now >= expiry_dt:
                # Expired entries are removed without sending another like.
                # Their notices are sent after all active entries are processed.
                autolike_data.pop(uid, None)
                expired_uids.append(uid)
                db["autolike_list"] = autolike_data
                save_db(db)
                continue

            days_left = get_autolike_days_left(expiry_dt, now)
            info["days_left"] = days_left

            region = info.get("region") or ""

            from urllib.parse import urlencode
            params_data = {"uid": uid, "key": API_KEY}
            if region:
                params_data["region"] = region
            params = urlencode(params_data)

            response = make_request(
                f"{AUTO_LIKE_API.rstrip('/')}/like?{params}"
            )

            if response == "TIMEOUT" or response is None:
                bot.send_message(
                    REQUIRED_GROUP_ID,
                    f"❌ No API response for UID <code>{html.escape(str(uid))}</code>",
                    parse_mode="HTML"
                )
                continue

            if response.status_code != 200:
                bot.send_message(
                    REQUIRED_GROUP_ID,
                    f"❌ API HTTP {response.status_code} for UID "
                    f"<code>{html.escape(str(uid))}</code>",
                    parse_mode="HTML"
                )
                continue

            result = response.json()

            if not isinstance(result, dict):
                raise ValueError("API response was not a JSON object")

            region = str(result.get("Region") or region or "Auto-detected")
            status = str(result.get("status", "")).strip()
            nickname = str(
                result.get("PlayerNickname") or info.get("nickname", "Unknown")
            )
            likes_given = safe_int(result.get("LikesGivenByAPI", 0), 0)

            if nickname:
                info["nickname"] = nickname

            if status == "1":
                info["total_likes"] = (
                    int(info.get("total_likes", 0) or 0) + likes_given
                )

                text_msg = (
                "✅ <b>AᴜᴛᴏLɪᴋᴇ Sᴇɴᴅ Sᴜᴄᴄᴇꜱꜱꜰᴜʟʟʏ!</b>\n"
                "━━━━━━━━━━━━━━━━━━━\n"
                f"👤 <b>Pʟᴀʏᴇʀ:</b> {html.escape(nickname)}\n"
                f"🌍 <b>Rᴇɢɪᴏɴ:</b> {html.escape(str(region))}\n"
                f"🆔 <b>ᴜɪᴅ:</b> {html.escape(uid)}\n"
                f"❤️ <b>Bᴇᴅᴏʀᴇ:</b> {html.escape(str(result.get('LikesbeforeCommand', 'N/A')))}\n"
                f"💝 <b>Aꜰᴛᴇʀ:</b> {html.escape(str(result.get('LikesafterCommand', 'N/A')))}\n"
                f"🤖 <b>Lɪᴋᴇꜱ Gɪᴠᴇɴ:</b> {likes_given}\n"
                f"📊 <b>Tᴏᴛᴀʟ Lɪᴋᴇꜱ:</b> {current.get('total_likes', 0)}\n"
                f"⏳ <b>Dᴀʏꜱ Lᴇꜰᴛ:</b> {days_left}\n"
                f"💥 <b>Exᴩɪʀᴇ ᴅᴀᴛᴇ:</b> {html.escape(str(info.get('expiry_date', info.get('expires_at', 'N/A'))))}\n"
                "━━━━━━━━━━━━━━━━━━━"
            )

            elif status == "2":
                text_msg = format_player_limit_message(
                    result, uid, region
                )

            else:
                text_msg = (
                    "❌ <b>API rejected UID</b>\n"
                    f"UID: <code>{html.escape(str(uid))}</code>\n"
                    f"<code>{html.escape(str(result)[:400])}</code>"
                )

            # Successful scheduled AutoLike: send the success text as video caption.
            # Other statuses remain normal text messages.
            if status == "1":
                try:
                    bot.send_video(
                        REQUIRED_GROUP_ID,
                        get_random_video(),
                        caption=convert_normal_emojis_to_premium(text_msg),
                        parse_mode="HTML"
                    )
                except Exception as video_error:
                    print(f"AutoLike success-video send error for UID {uid}: {video_error}")
                    bot.send_message(
                        REQUIRED_GROUP_ID,
                        convert_normal_emojis_to_premium(text_msg),
                        parse_mode="HTML"
                    )
            else:
                bot.send_message(
                    REQUIRED_GROUP_ID,
                    convert_normal_emojis_to_premium(text_msg),
                    parse_mode="HTML"
                )

        except Exception as exc:
            print(f"AutoLike worker error for UID {uid}: {exc}")

            try:
                bot.send_message(
                    REQUIRED_GROUP_ID,
                    f"❌ AutoLike error for UID "
                    f"<code>{html.escape(str(uid))}</code>: "
                    f"{html.escape(str(exc))}",
                    parse_mode="HTML"
                )
            except Exception:
                pass

        finally:
            db["autolike_list"] = autolike_data
            save_db(db)
            time.sleep(5)

    # Expiry notifications are delivered after today's active like requests.
    for expired_uid in expired_uids:
        try:
            bot.send_message(
                REQUIRED_GROUP_ID,
                "⌛ <b>AᴜᴛᴏLɪᴋᴇ Exᴩɪʀᴇᴅ & Rᴇᴍᴏᴠᴇᴅ</b>\n"
                f"🆔 UID: <code>{html.escape(str(expired_uid))}</code>\n"
                "ℹ️ Subscription ended at 4:00 AM IST.",
                parse_mode="HTML"
            )
        except Exception as expiry_error:
            print(f"AutoLike expiry notification error for UID {expired_uid}: {expiry_error}")

    if manual:
        bot.send_message(
            REQUIRED_GROUP_ID,
            "🌅 <b>AutoLike process completed.</b>"
        )

# ==========================================
# ⏰ SCHEDULER
# ==========================================
def daily_scheduler():
    global total_likes_used, user_success_logs

    while True:
        now = now_india()

        next_run = (
            now + datetime.timedelta(days=1)
        ).replace(hour=4, minute=0, second=0, microsecond=0)

        if now.hour < 4:
            next_run = now.replace(
                hour=4, minute=0, second=0, microsecond=0
            )

        wait_seconds = (next_run - now).total_seconds()

        if wait_seconds < 0:
            time.sleep(10)
            continue

        print(f"😴 Scheduler sleeping for {wait_seconds} seconds.")
        time.sleep(wait_seconds)

        reset_day = get_current_day_str()

        with stats_lock:
            db = load_db()
            db["daily_stats"] = {
                "date": reset_day,
                "total_likes_used": 0,
                "user_success_logs": {}
            }
            save_db(db)

            total_likes_used = 0
            user_success_logs = {}

        print(f"🔄 Daily like limit and user logs reset at {now_india()}")

        run_autolike_process(manual=False)
        time.sleep(60)


def _probe_api_health(api_name, api_base, timeout=(2.0, 2.0)):
    """Probe only the API host root; never submit a like request or expose credentials."""
    started = time.monotonic()
    try:
        response = requests.get(
            api_base.rstrip("/") + "/",
            timeout=timeout,
            allow_redirects=False,
            headers={"User-Agent": "TelegramBot-APIHealth/1.0"}
        )
        elapsed_ms = (time.monotonic() - started) * 1000
        status = "ONLINE" if 200 <= response.status_code < 300 else "REACHABLE"
        return {"name": api_name, "status": status,
                "emoji": "🟢" if status == "ONLINE" else "🟡",
                "response_ms": elapsed_ms, "http_code": response.status_code}
    except (requests.exceptions.Timeout, TimeoutError):
        elapsed_ms = (time.monotonic() - started) * 1000
        return {"name": api_name, "status": "TIMEOUT", "emoji": "🔴",
                "response_ms": elapsed_ms, "http_code": "N/A"}
    except requests.exceptions.ConnectionError:
        elapsed_ms = (time.monotonic() - started) * 1000
        return {"name": api_name, "status": "OFFLINE", "emoji": "🔴",
                "response_ms": elapsed_ms, "http_code": "N/A"}
    except requests.exceptions.RequestException:
        elapsed_ms = (time.monotonic() - started) * 1000
        return {"name": api_name, "status": "OFFLINE", "emoji": "🔴",
                "response_ms": elapsed_ms, "http_code": "N/A"}
    except Exception:
        elapsed_ms = (time.monotonic() - started) * 1000
        return {"name": api_name, "status": "OFFLINE", "emoji": "🔴",
                "response_ms": elapsed_ms, "http_code": "N/A"}


def check_like_api_health():
    """Check both Like APIs concurrently with a strict overall wait limit."""
    checks = [("Manual Like API", MANUAL_LIKE_API), ("AutoLike API", AUTO_LIKE_API)]
    executor = ThreadPoolExecutor(max_workers=2)
    futures = {executor.submit(_probe_api_health, name, url): name for name, url in checks}
    done, pending = wait(futures, timeout=4.5)
    results = []
    for future in done:
        try:
            results.append(future.result())
        except Exception:
            results.append({"name": futures[future], "status": "OFFLINE", "emoji": "🔴",
                            "response_ms": 4500.0, "http_code": "N/A"})
    for future in pending:
        future.cancel()
        results.append({"name": futures[future], "status": "TIMEOUT", "emoji": "🔴",
                        "response_ms": 4500.0, "http_code": "N/A"})
    executor.shutdown(wait=False, cancel_futures=True)
    order = {"Manual Like API": 0, "AutoLike API": 1}
    results.sort(key=lambda item: order.get(item["name"], 99))
    return results


# ==========================================
# 🚀 MAIN LOOP & CUSTOM COMMANDS
# ==========================================
@bot.message_handler(commands=['ping'])
def handle_ping_command(message):
    """Show bot status and bounded health checks for both Like APIs."""
    started = time.monotonic()
    try:
        sent = bot.reply_to(message, "⚡ <b>Running premium diagnostics...</b>")
        local_latency_ms = (time.monotonic() - started) * 1000
        api_health = check_like_api_health()

        uptime_seconds = max(0, int(time.monotonic() - PROCESS_START_TIME))
        days, rem = divmod(uptime_seconds, 86400)
        hours, rem = divmod(rem, 3600)
        minutes, seconds = divmod(rem, 60)
        uptime_text = f"{days}d {hours}h {minutes}m {seconds}s"

        lines = [
            "╭━━━━━━━━━━━━━━━━━━╮",
            "      ⚡ <b>Pʀᴇᴍɪᴜᴍ Sʏꜱᴛᴇᴍ Pɪɴɢ</b>",
            "╰━━━━━━━━━━━━━━━━━━╯",
            "",
            "🚀 <b>Bᴏᴛ Sᴛᴀᴛᴜꜱ:</b> 🟢 Oɴʟɪɴᴇ",
            f"⚡ <b>Bᴏᴛ Rᴇꜱᴩᴏɴꜱᴇ:</b> <code>{local_latency_ms:.0f} ms</code>",
            f"⏱ <b>Uᴩᴛɪᴍᴇ:</b> <code>{uptime_text}</code>",
            "",
            "🌐 <b>Lɪᴋᴇ API Hᴇᴀʟᴛʜ</b>",
        ]
        for api in api_health:
            lines.extend([
                f"{api['emoji']} <b>{html.escape(api['name'])}:</b> {api['status']}",
                f"   ⚡ <b>Response Time:</b> <code>{api['response_ms']:.0f} ms</code>",
                f"   📡 <b>HTTP Status:</b> <code>{html.escape(str(api['http_code']))}</code>",
            ])
        lines.extend(["", "🔐 <b>Security:</b> Secrets protected"])

        if message.from_user and is_admin(message.from_user.id):
            db = load_db()
            stats = db.get("daily_stats", {})
            used = safe_int(stats.get("total_likes_used", 0), 0)
            configured_limit = safe_int(db.get("global_limit", GLOBAL_LIMIT), GLOBAL_LIMIT)
            remaining = max(0, configured_limit - used)
            auto_count = len(db.get("autolike_list", {}))
            user_count = len(set(db.get("users", [])))
            group_count = len(db.get("allowed_groups", []))

            process_ram = "N/A"
            system_ram = "N/A"
            cpu_load = "N/A"
            try:
                with open("/proc/self/status", "r", encoding="utf-8") as proc_status:
                    for row in proc_status:
                        if row.startswith("VmRSS:"):
                            process_ram = f"{int(row.split()[1]) / 1024:.1f} MB"
                            break
            except (OSError, ValueError, IndexError):
                pass

            try:
                meminfo = {}
                with open("/proc/meminfo", "r", encoding="utf-8") as mem_file:
                    for row in mem_file:
                        key, value = row.split(":", 1)
                        meminfo[key] = int(value.strip().split()[0])
                total_mb = meminfo.get("MemTotal", 0) / 1024
                available_mb = meminfo.get("MemAvailable", 0) / 1024
                if total_mb > 0:
                    used_mb = total_mb - available_mb
                    system_ram = f"{used_mb:.0f}/{total_mb:.0f} MB ({used_mb / total_mb * 100:.1f}%)"
            except (OSError, ValueError, IndexError):
                pass

            try:
                cpu_load = " / ".join(f"{value:.2f}" for value in os.getloadavg())
            except (AttributeError, OSError):
                pass

            try:
                disk = shutil.disk_usage(os.getcwd())
                disk_text = f"{disk.free / (1024 ** 3):.2f} GB free / {disk.total / (1024 ** 3):.2f} GB"
            except OSError:
                disk_text = "N/A"

            try:
                db_size = f"{os.path.getsize(DB_FILE) / 1024:.1f} KB" if os.path.isfile(DB_FILE) else "Not created"
            except OSError:
                db_size = "N/A"

            telegram_status = "⚠️ Check failed"
            telegram_latency = "N/A"
            telegram_started = time.monotonic()
            try:
                bot.get_me(timeout=4)
                telegram_latency = f"{(time.monotonic() - telegram_started) * 1000:.0f} ms"
                telegram_status = "🟢 Connected"
            except Exception as telegram_exc:
                telegram_status = f"🔴 {html.escape(type(telegram_exc).__name__)}"

            db_status = "🟢 Available" if os.path.isfile(DB_FILE) else "🟡 Not created yet"
            api_key_status = "🟢 Configured (hidden)" if API_KEY else "🔴 Missing"
            token_status = "🟢 Configured (hidden)" if BOT_TOKEN else "🔴 Missing"

            lines.extend([
                "🖥 <b>Sᴇʀᴠᴇʀ Pᴇʀꜰᴏʀᴍᴀɴᴄᴇ</b>",
                "━━━━━━━━━━━━━━━━━━",
                f"💻 <b>Pʟᴀᴛꜰᴏʀᴍ:</b> {html.escape(platform.system())} {html.escape(platform.release())}",
                f"🐍 <b>Pʏᴛʜᴏɴ:</b> {html.escape(platform.python_version())}",
                f"🧩 <b>CPU Cᴏʀᴇꜱ:</b> {os.cpu_count() or 'N/A'}",
                f"📈 <b>CPU Lᴏᴀᴅ (1/5/15m):</b> {cpu_load}",
                f"🧠 <b>Pʀᴏᴄᴇꜱꜱ RAM:</b> {process_ram}",
                f"💾 <b>Sʏꜱᴛᴇᴍ RAM:</b> {system_ram}",
                f"📀 <b>Dɪꜱᴋ:</b> {disk_text}",
                f"🧵 <b>Aᴄᴛɪᴠᴇ Tʜʀᴇᴀᴅꜱ:</b> {threading.active_count()}",
                f"⚡ <b>Response API:</b> <code>{api['response_ms']:.0f} ms</code>",
                f"⚡ <b>Tᴇʟᴇɢʀᴀᴍ Lᴀᴛᴇɴᴄʏ:</b> {telegram_latency}",
                f"🔑 <b>Lɪᴋᴇ ᴀᴩɪ ᴋᴇʏ:</b> {api_key_status}",
                f"🛡 <b>Bᴏᴛ ᴛᴏᴋᴇɴ:</b> {token_status}",
                f"🌐 <b>Mᴀɴᴜᴀʟ API Hᴏꜱᴛ:</b> {html.escape(urlparse(MANUAL_LIKE_API).netloc or 'Not set')}",
                f"🌐 <b>Aᴜᴛᴏ API Hᴏꜱᴛ:</b> {html.escape(urlparse(AUTO_LIKE_API).netloc or 'Not set')}",
                "<i>API key and bot token values are never displayed.</i>",
            ])

        lines.extend(["", "━━━━━━━━━━━━━━━━━━", "✨ <i>Pᴏᴡᴇʀᴇᴅ ʙy Pʀᴇᴍɪᴜᴍ Bᴏᴛ Sᴜɴɪʟ</i>"])
        final_text = "\n".join(lines)
        bot.edit_message_text(final_text, chat_id=sent.chat.id,
                              message_id=sent.message_id, parse_mode="HTML")
    except Exception as exc:
        print(f"Ping command error: {type(exc).__name__}: {exc}")
        try:
            bot.reply_to(message, "⚠️ Ping check failed. Please try again.")
        except Exception:
            pass



@bot.message_handler(commands=['ban'])
def ban_user_command(message):
    if not message.from_user or not is_admin(message.from_user.id):
        return bot.reply_to(message, "⛔ <b>Admin only command.</b>")
    target_id = get_target_user_id(message)
    if not target_id:
        return bot.reply_to(message, "Usage: <code>/ban USER_ID</code>\nOr reply to a user's message with <code>/ban</code>.")
    if is_admin(target_id):
        return bot.reply_to(message, "❌ You cannot ban the bot administrator.")
    db = load_db()
    banned = db.setdefault("banned_users", {})
    banned[str(target_id)] = {
        "banned_by": message.from_user.id,
        "banned_at": now_india().strftime("%Y-%m-%d %H:%M:%S")
    }
    save_db(db)
    bot.reply_to(message, f"🚫 User <code>{target_id}</code> has been banned from using the bot.")


@bot.message_handler(commands=['unban'])
def unban_user_command(message):
    if not message.from_user or not is_admin(message.from_user.id):
        return bot.reply_to(message, "⛔ <b>Admin only command.</b>")
    target_id = get_target_user_id(message)
    if not target_id:
        return bot.reply_to(message, "Usage: <code>/unban USER_ID</code>\nOr reply to a user's message with <code>/unban</code>.")
    db = load_db()
    banned = db.setdefault("banned_users", {})
    if str(target_id) not in banned:
        return bot.reply_to(message, f"ℹ️ User <code>{target_id}</code> is not banned.")
    del banned[str(target_id)]
    save_db(db)
    bot.reply_to(message, f"✅ User <code>{target_id}</code> has been unbanned.")

@bot.message_handler(commands=['backup'])
def backup_database_command(message):
    """Send a database-only backup to the configured admin in a private chat."""
    try:
        if not message.from_user or not is_admin(message.from_user.id):
            bot.reply_to(message, "⛔ <b>Access denied.</b> This command is admin-only.")
            return

        if message.chat.type != "private":
            bot.reply_to(message, "🔒 For security, use /backup in the bot's private chat.")
            return

        # Export a consistent portable JSON snapshot from SQLite.
        backup_buffer = io.BytesIO()
        with db_lock:
            snapshot = load_db()
            backup_buffer.write(json.dumps(snapshot, ensure_ascii=False, indent=2).encode("utf-8"))

        backup_buffer.seek(0)
        timestamp = now_india().strftime("%Y%m%d_%H%M%S")
        backup_buffer.name = f"bot_database_backup_{timestamp}.json"
        bot.send_document(
            message.chat.id,
            backup_buffer,
            caption=(
                "✅ <b>Dᴀᴛᴀʙᴀꜱᴇ Bᴀᴄᴋᴜᴩ Rᴇᴀᴅʏ</b>\n\n"
                "📦 Bᴀᴄᴋᴜᴩ: <code>bot_database_backup.json</code> (JSON export)\n"
                "🔒 Aᴅᴍɪɴ-ᴏɴʟʏ ᴅᴇʟɪᴠᴇʀʏ\n"
                "🛡️ Boᴛ ᴛoᴋeɴ/API ᴋᴇʏ ᴀʀᴇ ɴᴏᴛ ɪɴᴄʟᴜᴅᴇᴅ ɪɴ ᴛʜɪꜱ ᴅᴀᴛᴀʙᴀꜱᴇ ʙᴀᴄᴋᴜᴩ."
            ),
            parse_mode="HTML"
        )
    except Exception as exc:
        print(f"BACKUP ERROR: {exc}")
        try:
            bot.reply_to(message, "❌ Backup create/send nahi ho paya. Logs check karein.")
        except Exception:
            pass

@bot.message_handler(commands=['help'])
def handle_help_command(message):
    help_text = (
        "🐼 <b>Thíѕ cσmmαndѕ íѕ Fσr Thє Admín only</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n\n"
        "• 🧬 /getid ➜ chαt/grσup ID chєck kαrєín.\n"
        "• 🛜 /broadcast [msg] ➜ All uѕєrѕ msg\n"
        "• 📐 /setlimit [limit] ➜ Dαílч líkє límít.\n"
        "• 🕸️ /uselimit [id] [limit] ➜ custom límít.\n\n"
        "• 🫠 /approve [group id] ➜ Grσup αccєѕѕ.\n"
        "• ⚠️ /disapprove [group id] ➜ αccєѕѕ rmv.\n"
        "• 👀 /listgroups ➜ Appσrσvєd grσupѕ líѕt.\n\n"
        "• 👾 /setlikeapi [url] ➜ Mαnuαl líkє API ѕєt.\n"
        "• 😴 /setautoapi [url] ➜ Autσlíkє API ѕєt.\n\n"
        "• ⏳ /autolike [srv] [uid] [day] ➜ AutσLíkє.\n"
        "• ⌛ /remove [uid] ➜ Autσlíkє ѕє rєmσvє.\n"
        "• 🗳️ /listuid ➜ Sαvєd UIDs chєck.\n"
        "• 🔋 /run ➜ Autσlíkє prσcєѕѕ Inѕtαntѕtαrt.\n\n"
        "• ⚙️ /ping ➜ Rᴇꜱᴩᴏɴᴇꜱ Tɪᴍᴇ Aɴᴅ Uᴩᴛɪᴍᴇ.\n\n"
        "• 🔧 /ban/unban [user_id]  ➜ Bᴀɴ/Uɴʙᴀɴ.\n" 
        "•       🤗  Dєvlσpєr ➜ Sᴜɴɪʟ\n\n"
    )
    try:
        bot.send_video(
            message.chat.id,
            get_random_video(),
            caption=convert_normal_emojis_to_premium(help_text),
            reply_to_message_id=message.message_id
        )
    except Exception as exc:
        print(f"Help Error: {exc}")
        bot.reply_to(message, convert_normal_emojis_to_premium(help_text))


def start_bot_loop():
    """
    Telegram polling loop based on the working HAMZA bot.
    infinity_polling handles transient polling failures internally; this outer
    loop is only a safety net if the polling function exits or raises.
    """
    retry_delay = 5
    max_retry_delay = 60

    while True:
        try:
            print("🚀 Telegram polling started...")

            # Keep one polling session alive. This is the same core approach
            # used by HAMZA.zip, with pending updates skipped on fresh startup.
            bot.infinity_polling(
                timeout=60,
                long_polling_timeout=60,
                skip_pending=True,
                restart_on_change=False,
            )

            # If infinity_polling returns normally, wait before starting again.
            print(f"⚠️ Telegram polling stopped. Reconnecting in {retry_delay}s...")
            time.sleep(retry_delay)
            retry_delay = min(retry_delay * 2, max_retry_delay)

        except KeyboardInterrupt:
            print("🛑 Bot stopped manually.")
            break

        except Exception as exc:
            error_text = str(exc).lower()
            status_code = getattr(getattr(exc, "result", None), "status_code", None)
            print(f"⚠️ Telegram polling error: {type(exc).__name__}: {exc}")

            if status_code == 409 or "409" in error_text or "conflict" in error_text or "terminated by other getupdates" in error_text:
                print(
                    "🛑 Telegram 409 Conflict: another process is using this bot token. "
                    "Stop the other bot instance before restarting this one."
                )
                break

            # Network unreachable / DNS / timeout errors need a network recovery,
            # not a tight restart loop. Retry with capped exponential backoff.
            print(f"🔄 Telegram reconnect scheduled in {retry_delay} seconds.")
            time.sleep(retry_delay)
            retry_delay = min(retry_delay * 2, max_retry_delay)


def acquire_single_instance_lock():
    """Allow only one process per bot token on this machine (even from another cwd)."""
    try:
        import fcntl
        import hashlib

        token_fingerprint = hashlib.sha256(BOT_TOKEN.encode("utf-8")).hexdigest()[:20]
        lock_path = os.path.join(tempfile.gettempdir(), f"telegram_bot_{token_fingerprint}.lock")
        lock_file = open(lock_path, "a+")
        try:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except (BlockingIOError, OSError):
            lock_file.close()
            print("🛑 This bot token is already running in another process on this device. Stop the old process first.")
            return False
        return lock_file  # Keep the file handle alive for the process lifetime.
    except ImportError:
        print("⚠️ Process locking is unavailable on this platform. Ensure only ONE bot instance is running.")
        return None
    except OSError as exc:
        print(f"⚠️ Could not create the process lock: {exc}. Ensure only ONE bot instance is running.")
        return None


if __name__ == "__main__":
    _instance_lock = acquire_single_instance_lock()
    if _instance_lock is False:
        raise SystemExit(0)

    threading.Thread(target=run_flask, daemon=True).start()
    threading.Thread(target=daily_scheduler, daemon=True).start()
    threading.Thread(target=keep_alive_pinger, daemon=True).start()
    start_bot_loop()
