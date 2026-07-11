"""
Zia Premium Bot - Telegram Account Generator Bot
"""

import logging
import os
import json
import re
import random
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, ConversationHandler, ContextTypes, filters
)

# ============ CONFIGURATION ============
BOT_TOKEN = "8868438826:AAH8Nrd5sl7-nwYigold-ObGRZowAhVvPns"
ADMIN_IDS = [8632939616]
BOT_USERNAME = "ziapremgen_bot"

# Premium sticker IDs (regular stickers)
PREMIUM_STICKERS = [
    "5353036831581544549", "5352836170709474118", "5355223755914223640",
    "5352743837502545676", "5235785534365769099", "5352851374893701941",
    "5235995270503734903", "5235576691581001547", "5235539295300754910"
]

# Animated Emoji file_ids - these are sticker file_ids for custom animated emojis
# To get working file_ids: forward the animated emoji to @getidsbot or @JsonDumpBot
PREMIUM_EMOJIS = {
    "wave": "6293797538860373333",
    "money": "6177045303959491385",
    "check": "6294064758840628757",
    "box": "6176952682989754426",
    "cart": "6176905893616031802",
    "link": "6203982793379154737",
    "gift": "5467908974613390803",
    "fire": "6170401663862444833",
    "star": "6169996644151465371",
    "crown": "6203870007537961769",
    "lock": "6203997009720904372",
    "unlock": "6328002666995652076",
    "green_circle": "6328017493222760489",
    "red_circle": "6327875261085783004",
    "warning": "6330125347207517441",
    "camera": "6329926812344260001",
    "hourglass": "6332581398485931268",
    "rocket": "6330119690735589166",
    "zap": "6329821890588185716",
    "trophy": "6332567079064966022",
    "heart": "6129494286506401122",
    "ghost": "6129792056589031358",
    "alien": "6129546277085520554",
    "robot": "6129888444245089008",
    "poo": "6129410405795110009",
    "clown": "6129579597441801084",
    "skull": "6129758830722030858",
    "devil": "6136389070521114052",
    "angel": "5244837092042750681",
    "cat": "5467538555158943525",
    "dog": "5445267414562389170",
    "fox": "5251203410396458957",
    "bear": "5253742260054409879",
    "panda": "5386367538735104399",
    "pig": "6179492129648152418",
    "cow": "6179258504902086636",
    "rabbit": "6204173309538472542",
    "mouse": "6201569481320306153",
    "hamster": "5260502250815513613",
    "wolf": "5361979846845014099",
    "lion": "5359735919706382382",
    "tiger": "5362034620562940839",
    "frog": "4956282853882069908",
    "monkey": "4956214478002717877",
    "koala": "4958534696645428119",
    "penguin": "4956287101604725699",
}

GCASH_NUMBER = "09497330622"
GCASH_NAME = "J.Q."

CODM_TIERS = {
    "1-100": {"price": 8, "label": "Level 1-100", "emoji": "🥉"},
    "100-200": {"price": 15, "label": "Level 100-200", "emoji": "🥈"},
    "200-300": {"price": 25, "label": "Level 200-300", "emoji": "🥇"},
    "300-400": {"price": 40, "label": "Level 300-400", "emoji": "💎"},
}

GAMES = {
    "ml": {"name": "Mlbb", "price": 6, "emoji": "⚔️", "description": "MLBB Accounts"},
    "codm": {"name": "Codm", "price": 8, "emoji": "🔫", "description": "CODM Accounts"}
}

DATA_DIR = "bot_data"
STOCK_DIR = os.path.join(DATA_DIR, "stock")
USERS_FILE = os.path.join(DATA_DIR, "users.json")
HISTORY_FILE = os.path.join(DATA_DIR, "history.json")
RECEIPTS_DIR = os.path.join(DATA_DIR, "receipts")
VOUCHERS_FILE = os.path.join(DATA_DIR, "vouchers.json")
PENDING_FILE = os.path.join(DATA_DIR, "pending_payments.json")
REFERRALS_FILE = os.path.join(DATA_DIR, "referrals.json")
BANS_FILE = os.path.join(DATA_DIR, "bans.json")
EVENTS_FILE = os.path.join(DATA_DIR, "events.json")

for d in [DATA_DIR, STOCK_DIR, RECEIPTS_DIR]:
    os.makedirs(d, exist_ok=True)

def get_emoji(name: str) -> str:
    """Get premium emoji sticker ID by name"""
    return PREMIUM_EMOJIS.get(name, "")

def get_premium_emoji_html(name: str) -> str:
    """Return HTML for premium emoji using tg-emoji"""
    emoji_id = PREMIUM_EMOJIS.get(name, "")
    if emoji_id:
        return f'<tg-emoji emoji-id="{emoji_id}">⭐</tg-emoji>'
    return "⭐"

def get_premium_sticker():
    """Get a random premium sticker ID"""
    return random.choice(PREMIUM_STICKERS)

# ============ DATA MANAGEMENT ============
class DataManager:
    @staticmethod
    def load_json(filepath, default=None):
        if default is None:
            default = {}
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return default

    @staticmethod
    def save_json(filepath, data):
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

    @staticmethod
    def get_user(user_id):
        users = DataManager.load_json(USERS_FILE)
        return users.get(str(user_id), {"balance": 0, "username": "", "joined": str(datetime.now())})

    @staticmethod
    def update_user(user_id, data):
        users = DataManager.load_json(USERS_FILE)
        users[str(user_id)] = data
        DataManager.save_json(USERS_FILE, users)

    @staticmethod
    def add_history(user_id, game_code, amount, lines_count, tier=None):
        history = DataManager.load_json(HISTORY_FILE, [])
        entry = {
            "user_id": str(user_id), "game": game_code, "amount": amount,
            "lines": lines_count, "date": str(datetime.now()),
            "id": ''.join(__import__('random').choices(__import__('string').ascii_uppercase + __import__('string').digits, k=8))
        }
        if tier:
            entry["tier"] = tier
        history.append(entry)
        DataManager.save_json(HISTORY_FILE, history)

    @staticmethod
    def get_user_history(user_id):
        history = DataManager.load_json(HISTORY_FILE, [])
        return [h for h in history if h["user_id"] == str(user_id)]

    @staticmethod
    def get_vouchers():
        return DataManager.load_json(VOUCHERS_FILE, {})

    @staticmethod
    def save_vouchers(vouchers):
        DataManager.save_json(VOUCHERS_FILE, vouchers)

    @staticmethod
    def get_pending():
        return DataManager.load_json(PENDING_FILE, {})

    @staticmethod
    def save_pending(pending):
        DataManager.save_json(PENDING_FILE, pending)

    @staticmethod
    def get_referrals():
        return DataManager.load_json(REFERRALS_FILE, {})

    @staticmethod
    def save_referrals(referrals):
        DataManager.save_json(REFERRALS_FILE, referrals)

    @staticmethod
    def get_referral_data(user_id):
        referrals = DataManager.get_referrals()
        return referrals.get(str(user_id), {
            "referrer": None, "referrals": [], "points": 0,
            "approved_purchases": 0, "total_approved_purchases": 0, "points_awarded_count": 0
        })

    @staticmethod
    def update_referral_data(user_id, data):
        referrals = DataManager.get_referrals()
        referrals[str(user_id)] = data
        DataManager.save_referrals(referrals)

    @staticmethod
    def add_referral(referrer_id, referred_id):
        referrer_data = DataManager.get_referral_data(referrer_id)
        referred_data = DataManager.get_referral_data(referred_id)
        if referred_data.get("referrer") is not None:
            return False
        if str(referred_id) == str(referrer_id):
            return False
        referred_data["referrer"] = str(referrer_id)
        DataManager.update_referral_data(referred_id, referred_data)
        if str(referred_id) not in referrer_data.get("referrals", []):
            referrer_data.setdefault("referrals", []).append(str(referred_id))
            DataManager.update_referral_data(referrer_id, referrer_data)
        return True

    @staticmethod
    def process_referral_purchase(user_id, amount):
        referral_data = DataManager.get_referral_data(user_id)
        referrer_id = referral_data.get("referrer")
        if not referrer_id:
            return
        referrer_data = DataManager.get_referral_data(referrer_id)
        referral_data["approved_purchases"] = referral_data.get("approved_purchases", 0) + 1
        DataManager.update_referral_data(user_id, referral_data)
        referrer_data["total_approved_purchases"] = referrer_data.get("total_approved_purchases", 0) + 1
        total_approved = referrer_data["total_approved_purchases"]
        already_awarded = referrer_data.get("points_awarded_count", 0)
        milestones = total_approved // 2
        new_milestones = milestones - already_awarded
        if new_milestones > 0:
            referrer_data["points"] = referrer_data.get("points", 0) + (new_milestones * 3)
            referrer_data["points_awarded_count"] = milestones
            DataManager.update_referral_data(referrer_id, referrer_data)
            user_data = DataManager.get_user(int(referrer_id))
            user_data["balance"] = user_data.get("balance", 0) + (new_milestones * 3)
            DataManager.update_user(int(referrer_id), user_data)

    @staticmethod
    def get_referral_stats(user_id):
        referral_data = DataManager.get_referral_data(user_id)
        referrals = referral_data.get("referrals", [])
        total_bought = 0
        for ref_id in referrals:
            ref_data = DataManager.get_referral_data(ref_id)
            if ref_data.get("approved_purchases", 0) > 0:
                total_bought += 1
        return {
            "total_referrals": len(referrals), "total_bought": total_bought,
            "total_points": referral_data.get("points", 0),
            "total_approved_purchases": referral_data.get("total_approved_purchases", 0),
            "referral_link": f"https://t.me/{BOT_USERNAME}?start=ref_{user_id}"
        }

    @staticmethod
    def get_bans():
        return DataManager.load_json(BANS_FILE, {"banned": [], "reasons": {}})

    @staticmethod
    def save_bans(bans):
        DataManager.save_json(BANS_FILE, bans)

    @staticmethod
    def is_banned(user_id):
        return str(user_id) in DataManager.get_bans().get("banned", [])

    @staticmethod
    def ban_user(user_id, reason="No reason"):
        bans = DataManager.get_bans()
        if str(user_id) not in bans.get("banned", []):
            bans.setdefault("banned", []).append(str(user_id))
            bans.setdefault("reasons", {})[str(user_id)] = reason
            DataManager.save_bans(bans)
            return True
        return False

    @staticmethod
    def unban_user(user_id):
        bans = DataManager.get_bans()
        if str(user_id) in bans.get("banned", []):
            bans["banned"].remove(str(user_id))
            if str(user_id) in bans.get("reasons", {}):
                del bans["reasons"][str(user_id)]
            DataManager.save_bans(bans)
            return True
        return False

    @staticmethod
    def get_events():
        return DataManager.load_json(EVENTS_FILE, {})

    @staticmethod
    def save_events(events):
        DataManager.save_json(EVENTS_FILE, events)

    @staticmethod
    def create_event(event_id, name, prize, duration_value, duration_unit, max_winners):
        multiplier = {"seconds": 1, "minutes": 60, "hours": 3600, "days": 86400, "weeks": 604800}
        total_seconds = int(duration_value) * multiplier.get(duration_unit, 3600)
        end_time = datetime.now() + timedelta(seconds=total_seconds)
        events = DataManager.get_events()
        events[event_id] = {
            "name": name, "prize": float(prize), "duration_value": int(duration_value),
            "duration_unit": duration_unit, "ends_at": str(end_time), "active": True,
            "max_winners": int(max_winners), "winners": [], "participants": [],
            "created_at": str(datetime.now())
        }
        DataManager.save_events(events)
        return events[event_id]

    @staticmethod
    def get_active_events(context=None):
        events = DataManager.get_events()
        active = {}
        now = datetime.now()
        for eid, event in events.items():
            if event.get("active", False):
                try:
                    end = datetime.fromisoformat(event["ends_at"])
                    if now < end:
                        active[eid] = event
                    else:
                        DataManager.end_event_and_pick_winners(eid, context)
                except:
                    active[eid] = event
        return active

    @staticmethod
    def end_event_and_pick_winners(event_id, context=None):
        events = DataManager.get_events()
        if event_id not in events:
            return None
        event = events[event_id]
        event["active"] = False
        participants = event.get("participants", [])
        max_winners = event.get("max_winners", 1)
        winners = []
        if participants:
            random.shuffle(participants)
            winners = participants[:max_winners]
            event["winners"] = winners

            # Get stored usernames or fallback to users.json
            participant_usernames = event.get("participant_usernames", {})
            all_users = DataManager.load_json(USERS_FILE, {})

            # Process winners and build winner list with usernames
            winner_usernames = []
            for winner_id in winners:
                user_bal = DataManager.get_user(int(winner_id))
                old_balance = user_bal.get("balance", 0)
                new_balance = old_balance + event["prize"]
                user_bal["balance"] = new_balance
                DataManager.update_user(int(winner_id), user_bal)

                # Get winner username (prefer stored, fallback to users.json)
                winner_username = participant_usernames.get(str(winner_id), "")
                if not winner_username:
                    winner_user = all_users.get(str(winner_id), {})
                    winner_username = winner_user.get("username", "")
                winner_usernames.append(f"@{winner_username}" if winner_username else f"User {winner_id}")

                # Notify winner with their updated balance
                if context:
                    try:
                        context.bot.send_message(
                            int(winner_id),
                            f"🎉 <b>CONGRATULATIONS! You WON!</b>\n\n"
                            f"📌 Event: <b>{event['name']}</b>\n"
                            f"🎁 Prize: ₱{event['prize']}\n"
                            f"💰 Old Balance: ₱{old_balance}\n"
                            f"💎 New Balance: ₱{new_balance}\n\n"
                            f"Thank you for participating! 🍀",
                            parse_mode="HTML"
                        )
                    except Exception as e:
                        logging.error(f"Failed to notify winner {winner_id}: {e}")

            # Build winners announcement message
            winners_text = "\n🏆 ".join(winner_usernames) if winner_usernames else "No winners"
            if winner_usernames:
                winners_text = "🏆 " + "\n🏆 ".join(winner_usernames)

            broadcast_msg = (
                f"🎉 <b>EVENT ENDED!</b>\n\n"
                f"📌 <b>{event['name']}</b>\n"
                f"🎁 Prize: ₱{event['prize']} each\n"
                f"🏆 Winners ({len(winners)}/{max_winners}):\n"
                f"{winners_text}\n\n"
                f"👥 Total participants: {len(participants)}\n"
                f"Thank you all for participating! 🙏"
            )

            # Notify ALL participants about the winners
            if context:
                for participant_id in participants:
                    try:
                        # Skip if already notified as winner (they got the winner message)
                        if participant_id not in winners:
                            context.bot.send_message(
                                int(participant_id),
                                broadcast_msg,
                                parse_mode="HTML"
                            )
                    except Exception as e:
                        logging.error(f"Failed to notify participant {participant_id}: {e}")

        DataManager.save_events(events)
        return winners

    @staticmethod
    def join_event(user_id, event_id):
        events = DataManager.get_events()
        if event_id not in events:
            return False, "Event not found"
        if not events[event_id].get("active", False):
            return False, "Event has ended"
        user_str = str(user_id)
        if user_str in events[event_id].get("participants", []):
            return False, "Already joined"
        if "participants" not in events[event_id]:
            events[event_id]["participants"] = []
        events[event_id]["participants"].append(user_str)
        # Store participant usernames for event end announcements
        user_data = DataManager.get_user(user_id)
        username = user_data.get("username", "")
        if "participant_usernames" not in events[event_id]:
            events[event_id]["participant_usernames"] = {}
        events[event_id]["participant_usernames"][user_str] = username
        DataManager.save_events(events)
        return True, "Joined successfully"

    @staticmethod
    def get_user_event_status(user_id, event_id):
        events = DataManager.get_events()
        if event_id not in events:
            return None
        event = events[event_id]
        user_str = str(user_id)
        return {
            "joined": user_str in event.get("participants", []),
            "won": user_str in event.get("winners", []), "event": event
        }

    @staticmethod
    def get_all_users():
        return DataManager.load_json(USERS_FILE, {})

# ============ STOCK MANAGER ============
class StockManager:
    @staticmethod
    def get_stock_file(game_code, tier=None):
        return os.path.join(STOCK_DIR, f"{game_code}_{tier}.txt" if tier else f"{game_code}.txt")

    @staticmethod
    def parse_accounts(content):
        if not content or not content.strip():
            return []
        lines = content.split('\n')
        accounts, current_account = [], []
        for i, line in enumerate(lines):
            stripped = line.strip()
            is_new = False
            if re.match(r'^[=#\-\*]{5,}$', stripped) or re.match(r'^Account:', stripped, re.IGNORECASE):
                is_new = True
            elif stripped and i > 0:
                prev = lines[i-1].strip() if i > 0 else ""
                prev2 = lines[i-2].strip() if i > 1 else ""
                if not prev and not prev2 and re.match(r'^(Email|UID|Username|Login|Account):', stripped, re.IGNORECASE):
                    is_new = True
            if is_new and current_account:
                acc_text = '\n'.join(current_account).strip()
                if acc_text and len(acc_text) > 10:
                    accounts.append(acc_text)
                current_account = []
            if not re.match(r'^[=#\-\*]{5,}$', stripped):
                current_account.append(line)
        if current_account:
            acc_text = '\n'.join(current_account).strip()
            if acc_text and len(acc_text) > 10:
                accounts.append(acc_text)
        return accounts

    @staticmethod
    def get_stock_count(game_code, tier=None):
        filepath = StockManager.get_stock_file(game_code, tier)
        if not os.path.exists(filepath):
            return 0
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return len(StockManager.parse_accounts(f.read()))
        except:
            return 0

    @staticmethod
    def get_accounts(game_code, count, tier=None):
        filepath = StockManager.get_stock_file(game_code, tier)
        if not os.path.exists(filepath):
            return []
        with open(filepath, 'r', encoding='utf-8') as f:
            accounts = StockManager.parse_accounts(f.read())
        if len(accounts) < count:
            return []
        selected, remaining = accounts[:count], accounts[count:]
        with open(filepath, 'w', encoding='utf-8') as f:
            for i, acc in enumerate(remaining):
                if i > 0:
                    f.write('\n' + '='*50 + '\n\n')
                f.write(acc)
        return selected

    @staticmethod
    def add_stock_from_file(game_code, file_path, tier=None):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                new_content = f.read().strip()
            if not new_content:
                return 0
            new_accounts = StockManager.parse_accounts(new_content)
            if not new_accounts:
                return 0
            filepath = StockManager.get_stock_file(game_code, tier)
            existing_accounts = []
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    existing = f.read().strip()
                if existing:
                    existing_accounts = StockManager.parse_accounts(existing)
            all_accounts = existing_accounts + new_accounts
            with open(filepath, 'w', encoding='utf-8') as f:
                for i, acc in enumerate(all_accounts):
                    if i > 0:
                        f.write('\n' + '='*50 + '\n\n')
                    f.write(acc)
            return len(new_accounts)
        except Exception as e:
            logging.error(f"Error adding stock: {e}")
            return 0

# ============ STATES ============
(STATE_MAIN, STATE_GENERATE_GAME, STATE_GENERATE_AMOUNT, STATE_ADD_BALANCE_AMOUNT,
 STATE_ADD_BALANCE_RECEIPT, STATE_ADMIN_MENU, STATE_ADMIN_SELECT_GAME, STATE_ADMIN_UPLOAD,
 STATE_ADMIN_BROADCAST, STATE_ADMIN_PRICE_GAME, STATE_ADMIN_PRICE_SET, STATE_ADMIN_VOUCHER,
 STATE_REDEEM_VOUCHER, STATE_HELP, STATE_REFERRAL, STATE_CODM_TIER, STATE_ADMIN_BAN,
 STATE_ADMIN_UNBAN, STATE_ADMIN_EVENT_NAME, STATE_ADMIN_EVENT_PRIZE,
 STATE_ADMIN_EVENT_WINNERS, STATE_ADMIN_EVENT_DURATION, STATE_EVENT_JOIN,
 STATE_ADMIN_PRICE_TIER_SELECT, STATE_ADMIN_PRICE_TIER_SET,
 STATE_ADMIN_EVENT_DURATION_UNIT) = range(26)

# ============ HELPERS ============
async def send_premium_sticker(context, chat_id):
    try:
        await context.bot.send_sticker(chat_id=chat_id, sticker=get_premium_sticker())
    except Exception as e:
        logging.error(f"Sticker error: {e}")

async def send_animated_emoji(context, chat_id, name: str = None):
    """Send animated emoji by name (e.g. 'wave', 'money', 'check') or random if no name"""
    try:
        if name and name in PREMIUM_EMOJIS:
            await context.bot.send_sticker(chat_id=chat_id, sticker=PREMIUM_EMOJIS[name])
        else:
            await context.bot.send_sticker(chat_id=chat_id, sticker=random.choice(list(PREMIUM_EMOJIS.values())))
    except Exception as e:
        logging.error(f"Emoji error: {e}")

# ============ KEYBOARDS ============
def main_menu_keyboard(is_admin=False):
    buttons = [
        [InlineKeyboardButton("📦 Generate", callback_data="menu_generate")],
        [InlineKeyboardButton("💰 Balance", callback_data="menu_balance"),
         InlineKeyboardButton("💳 Add Balance", callback_data="menu_add_balance")],
        [InlineKeyboardButton("🎟️ Redeem Voucher", callback_data="menu_redeem"),
         InlineKeyboardButton("📜 History", callback_data="menu_history")],
        [InlineKeyboardButton("👥 Referral", callback_data="menu_referral"),
         InlineKeyboardButton("❓ Help", callback_data="menu_help")],
        [InlineKeyboardButton("🎉 Events", callback_data="menu_events")],
    ]
    if is_admin:
        buttons.append([InlineKeyboardButton("🔐 Admin Panel", callback_data="menu_admin")])
    return InlineKeyboardMarkup(buttons)

def games_keyboard():
    buttons = []
    for code, info in GAMES.items():
        stock = StockManager.get_stock_count(code)
        tier_text = " | Tiers: 1-100, 100-200, 200-300, 300-400" if code == "codm" else f" (Stock: {stock})"
        buttons.append([InlineKeyboardButton(
            f"{info['emoji']} {info['name']} - ₱{info['price']}{tier_text}",
            callback_data=f"game_{code}")])
    buttons.append([InlineKeyboardButton("🔙 Back", callback_data="back_main")])
    return InlineKeyboardMarkup(buttons)

def codm_tier_keyboard():
    buttons = []
    for tier_key, tier_info in CODM_TIERS.items():
        stock = StockManager.get_stock_count("codm", tier_key)
        buttons.append([InlineKeyboardButton(
            f"{tier_info['emoji']} {tier_info['label']} - ₱{tier_info['price']} (Stock: {stock})",
            callback_data=f"codm_tier_{tier_key}")])
    buttons.append([InlineKeyboardButton("🔙 Back", callback_data="menu_generate")])
    return InlineKeyboardMarkup(buttons)

def admin_keyboard():
    buttons = [
        [InlineKeyboardButton("📥 Add Stock", callback_data="admin_add_stock")],
        [InlineKeyboardButton("💰 Change Price", callback_data="admin_change_price")],
        [InlineKeyboardButton("🎟️ Create Voucher", callback_data="admin_voucher")],
        [InlineKeyboardButton("📊 View Stock", callback_data="admin_view_stock")],
        [InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast")],
        [InlineKeyboardButton("👥 User Stats", callback_data="admin_stats")],
        [InlineKeyboardButton("🚫 Ban User", callback_data="admin_ban")],
        [InlineKeyboardButton("✅ Unban User", callback_data="admin_unban")],
        [InlineKeyboardButton("🎉 Create Event", callback_data="admin_event")],
        [InlineKeyboardButton("📋 View Events", callback_data="admin_view_events")],
        [InlineKeyboardButton("🔙 Back", callback_data="back_main")]
    ]
    return InlineKeyboardMarkup(buttons)

def back_keyboard(callback="back_main"):
    return InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data=callback)]])

def approve_keyboard(user_id, amount):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ Approve", callback_data=f"approve_{user_id}_{amount}"),
         InlineKeyboardButton("❌ Decline", callback_data=f"decline_{user_id}")]
    ])

def admin_price_tier_keyboard():
    buttons = []
    for tier_key, tier_info in CODM_TIERS.items():
        buttons.append([InlineKeyboardButton(
            f"{tier_info['emoji']} {tier_info['label']} - ₱{tier_info['price']}",
            callback_data=f"price_tier_{tier_key}")])
    buttons.append([InlineKeyboardButton("🔙 Back", callback_data="menu_admin")])
    return InlineKeyboardMarkup(buttons)

# ============ HANDLERS ============
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if DataManager.is_banned(user.id):
        bans = DataManager.get_bans()
        reason = bans.get("reasons", {}).get(str(user.id), "No reason")
        await update.message.reply_text(
            f"🚫 <b>You are banned!</b>\n\nReason: {reason}", parse_mode="HTML")
        return ConversationHandler.END
    user_data = DataManager.get_user(user.id)
    user_data["username"] = user.username or user.first_name
    DataManager.update_user(user.id, user_data)
    args = context.args
    if args and args[0].startswith("ref_"):
        referrer_id = args[0].replace("ref_", "")
        if referrer_id != str(user.id):
            if DataManager.add_referral(referrer_id, user.id):
                try:
                    await context.bot.send_message(
                        int(referrer_id),
                        f"🎉 <b>New Referral!</b>\n\n👤 <a href=\"tg://user?id={user.id}\">{user.first_name}</a> joined!\n"
                        f"💎 They earn you 3 pts per 2 approved purchases.", parse_mode="HTML")
                except:
                    pass
    is_admin = user.id in ADMIN_IDS
    welcome = f"<b>{get_premium_emoji_html('wave')}{get_premium_emoji_html('wolf')}{get_premium_emoji_html('zap')}{get_premium_emoji_html('ghost')}{get_premium_emoji_html('alien')}{get_premium_emoji_html('camera')}</b>\n\n<b>Welcome, {user.first_name}!</b>.                 {get_premium_emoji_html('wave')}{get_premium_emoji_html('wolf')}{get_premium_emoji_html('zap')}{get_premium_emoji_html('ghost')}{get_premium_emoji_html('alien')}{get_premium_emoji_html('camera')}\n\n{get_premium_emoji_html('poo')} All accounts are <b>UNCHECKED</b> we do not verify if it's banned or not.\n\n{get_premium_emoji_html('money')} Balance: ₱{user_data['balance']}"
    if update.callback_query:
        await update.callback_query.edit_message_text(welcome, reply_markup=main_menu_keyboard(is_admin), parse_mode="HTML")
    else:
        await update.message.reply_text(welcome, reply_markup=main_menu_keyboard(is_admin), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_MAIN

async def menu_generate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(f"{get_premium_emoji_html('lock')}<b>Select Game To Buy And Get Full Info If You Need Help Contact @Maisanyvokei.{get_premium_emoji_html('star')}{get_premium_emoji_html('crown')}</b>", reply_markup=games_keyboard(), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_GENERATE_GAME

async def select_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    game_code = query.data.replace("game_", "")
    context.user_data["selected_game"] = game_code
    if game_code == "codm":
        await query.edit_message_text(f"{get_premium_emoji_html('alien')}<b>Call of Duty Mobile</b>\n\nSelect tier:", reply_markup=codm_tier_keyboard(), parse_mode="HTML")
        await send_premium_sticker(context, update.effective_chat.id)
        await send_animated_emoji(context, update.effective_chat.id)
        return STATE_CODM_TIER
    stock = StockManager.get_stock_count(game_code)
    text = f"{get_premium_emoji_html('poo')}<b>Account Generator</b>\n\n⚔️ <b>Mobile Legends</b>\n{get_premium_emoji_html('green_circle')} ₱{GAMES[game_code]['price']} / account\n{get_premium_emoji_html('robot')} Stock: {stock}\n\nSend quantity:"
    await query.edit_message_text(text, reply_markup=back_keyboard("menu_generate"), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_GENERATE_AMOUNT

async def select_codm_tier(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    tier = query.data.replace("codm_tier_", "")
    context.user_data["selected_tier"] = tier
    tier_info = CODM_TIERS[tier]
    stock = StockManager.get_stock_count("codm", tier)
    text = f"{get_premium_emoji_html('poo')} <b>CODM</b>\n\n{tier_info['emoji']} <b>{tier_info['label']}</b>\n{get_premium_emoji_html('green_circle')} ₱{tier_info['price']} / account\n{get_premium_emoji_html('robot')} Stock: {stock}\n\nSend quantity:"
    await query.edit_message_text(text, reply_markup=back_keyboard("menu_generate"), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_GENERATE_AMOUNT

async def process_generate_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_data = DataManager.get_user(user.id)
    game_code = context.user_data.get("selected_game")
    tier = context.user_data.get("selected_tier")
    try:
        amount = int(update.message.text.strip())
        if amount < 1:
            raise ValueError
    except ValueError:
        await update.message.reply_text(f"{get_premium_emoji_html('warning')} Enter a valid number.")
        return STATE_GENERATE_AMOUNT
    unit_price = CODM_TIERS[tier]["price"] if (game_code == "codm" and tier) else GAMES[game_code]["price"]
    total = amount * unit_price
    if user_data["balance"] < total:
        await update.message.reply_text(f"{get_premium_emoji_html('warning')}Insufficient balance! Need ₱{total}", reply_markup=back_keyboard())
        await send_premium_sticker(context, update.effective_chat.id)
        await send_animated_emoji(context, update.effective_chat.id)
        return STATE_MAIN
    if StockManager.get_stock_count(game_code, tier) < amount:
        await update.message.reply_text("❌ Out of stock!", reply_markup=back_keyboard())
        await send_premium_sticker(context, update.effective_chat.id)
        await send_animated_emoji(context, update.effective_chat.id)
        return STATE_MAIN
    accounts = StockManager.get_accounts(game_code, amount, tier)
    if not accounts:
        await update.message.reply_text("❌ Error retrieving accounts.")
        return STATE_MAIN
    user_data["balance"] -= total
    DataManager.update_user(user.id, user_data)
    DataManager.add_history(user.id, game_code, total, amount, tier)
    filename = f"{game_code.upper()}_{tier or ''}_{amount}x_{datetime.now().strftime('%H%M%S')}.txt"
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write("╔" + "═"*58 + "╗\n")
        f.write("║" + " "*15 + "ZIA PREMIUM BOT" + " "*27 + "║\n")
        f.write("╠" + "═"*58 + "╣\n")
        f.write(f"║  Game: {GAMES[game_code]['name']:<49}║\n")
        if tier:
            f.write(f"║  Tier: {CODM_TIERS[tier]['label']:<49}║\n")
        f.write(f"║  Qty: {amount:<46}║\n")
        f.write(f"║  Cost: ₱{total:<43}║\n")
        f.write(f"║  Balance: ₱{user_data['balance']:<40}║\n")
        f.write("╚" + "═"*58 + "╝\n\n")
        for i, acc in enumerate(accounts, 1):
            f.write(f"--- ACCOUNT #{i} ---\n{acc}\n\n")
    tier_text = f" ({CODM_TIERS[tier]['label']})" if tier else ""
    await update.message.reply_document(
        document=open(filepath, 'rb'),
        caption=f"{get_premium_emoji_html('crown')} <b>{amount}</b> {GAMES[game_code]['emoji']} <b>{GAMES[game_code]['name']}</b>{tier_text} delivered!\n Deducted: ₱{total}\n{get_premium_emoji_html('alien')} Balance: ₱{user_data['balance']}",
        parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    os.remove(filepath)
    return STATE_MAIN

async def menu_balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_data = DataManager.get_user(update.effective_user.id)
    await query.edit_message_text(f"{get_premium_emoji_html('money')} <b>Balance</b>{get_premium_emoji_html('money')}\n\n{get_premium_emoji_html('box')} ₱{user_data['balance']} No Balance? Contact @maisanyvokei Or Click Add Balance To Top Up.{get_premium_emoji_html('cart')}", reply_markup=back_keyboard(), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_MAIN

async def menu_add_balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(f"{get_premium_emoji_html('alien')}{get_premium_emoji_html('clown')}<b>Add Balance</b>\n\n{get_premium_emoji_html('warning')}Enter amount (min ₱10):", reply_markup=back_keyboard(), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_ADD_BALANCE_AMOUNT

async def process_add_balance_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        amount = int(update.message.text.strip())
        if amount < 10:
            raise ValueError
    except ValueError:
        await update.message.reply_text("❌ Minimum ₱10.")
        return STATE_ADD_BALANCE_AMOUNT
    context.user_data["payment_amount"] = amount
    qr_path = "gcash_qr.png"
    text = f"💳 <b>Payment: ₱{amount}</b>\n\n📱 GCash: <code>{GCASH_NUMBER}</code>\n👤 Name: {GCASH_NAME}\n\n📸 Upload receipt now."
    if os.path.exists(qr_path):
        try:
            await update.message.reply_photo(photo=open(qr_path, 'rb'), caption=text, parse_mode="HTML")
        except:
            await update.message.reply_text(text, parse_mode="HTML")
    else:
        await update.message.reply_text(text, parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_ADD_BALANCE_RECEIPT

async def process_receipt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    amount = context.user_data.get("payment_amount", 0)
    photo = update.message.photo[-1]
    receipt_file = os.path.join(RECEIPTS_DIR, f"receipt_{user.id}_{datetime.now().strftime('%H%M%S')}.jpg")
    file = await photo.get_file()
    await file.download_to_drive(receipt_file)
    pending = DataManager.get_pending()
    pending[str(user.id)] = {"amount": amount, "receipt": receipt_file, "time": str(datetime.now()), "username": user.username or user.first_name}
    DataManager.save_pending(pending)
    for admin_id in ADMIN_IDS:
        try:
            await context.bot.send_message(admin_id, f"🚨 <b>New Payment</b>\n\n👤 @{user.username or user.first_name}\n🆔 <code>{user.id}</code>\n💰 ₱{amount}", reply_markup=approve_keyboard(user.id, amount), parse_mode="HTML")
            await context.bot.send_photo(admin_id, photo=open(receipt_file, 'rb'))
        except Exception as e:
            logging.error(f"Admin notify failed: {e}")
    await update.message.reply_text("✅ Receipt submitted! Waiting for approval.", reply_markup=back_keyboard(), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_MAIN

async def menu_history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    history = DataManager.get_user_history(update.effective_user.id)
    if not history:
        await query.edit_message_text("🔍 No history.", reply_markup=back_keyboard(), parse_mode="HTML")
        await send_premium_sticker(context, update.effective_chat.id)
        await send_animated_emoji(context, update.effective_chat.id)
        return STATE_MAIN
    text = "📜 <b>History</b>\n\n"
    for h in history[-10:]:
        name = GAMES.get(h["game"], {}).get("name", h["game"])
        tier = f" [{h['tier']}]" if h.get("tier") else ""
        text += f"🆔 {h['id']} | {name}{tier} | ₱{h['amount']} | {h['lines']} accs\n"
    await query.edit_message_text(text, reply_markup=back_keyboard(), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_MAIN

async def menu_referral(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    stats = DataManager.get_referral_stats(update.effective_user.id)
    text = (f"{get_premium_emoji_html('crown')} <b>Referral System</b>\n\n{get_premium_emoji_html('robot')} <code>{stats['referral_link']}</code>\n\n"
            f"{get_premium_emoji_html('lock')}Total: <b>{stats['total_referrals']}</b>\n{get_premium_emoji_html('poo')} Bought: <b>{stats['total_bought']}</b>\n"
            f"{get_premium_emoji_html('unlock')} Points: <b>{stats['total_points']}</b>\n\n{get_premium_emoji_html('clown')} 2 approved purchases = 3 pts (₱3)")
    await query.edit_message_text(text, reply_markup=back_keyboard(), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_REFERRAL

async def menu_events(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    active = DataManager.get_active_events(context)
    if not active:
        await query.edit_message_text(f"{get_premium_emoji_html('wave')}{get_premium_emoji_html('wolf')}{get_premium_emoji_html('zap')}{get_premium_emoji_html('ghost')}{get_premium_emoji_html('alien')}{get_premium_emoji_html('camera')}.                          No active events yet.", reply_markup=back_keyboard(), parse_mode="HTML")
        await send_premium_sticker(context, update.effective_chat.id)
        await send_animated_emoji(context, update.effective_chat.id)
        return STATE_MAIN
    text = "🎉 <b>Active Events</b>\n\n"
    buttons = []
    for eid, event in active.items():
        status = DataManager.get_user_event_status(update.effective_user.id, eid)
        joined = "✅ Joined" if status and status.get("joined") else "❌ Not Joined"
        count = len(event.get("participants", []))
        text += (f"📌 <b>{event['name']}</b>\n⏰ {event['duration_value']} {event['duration_unit']}\n"
                 f"🎁 ₱{event['prize']} | 🏆 {event['max_winners']} winners\n👥 Joined: {count} | {joined}\n\n")
        if not (status and status.get("joined")):
            buttons.append([InlineKeyboardButton(f"🎉 Join {event['name']}", callback_data=f"join_event_{eid}")])
    buttons.append([InlineKeyboardButton("🔙 Back", callback_data="back_main")])
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(buttons), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_EVENT_JOIN

async def join_event_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user = update.effective_user
    event_id = query.data.replace("join_event_", "")
    events = DataManager.get_events()
    if event_id not in events or not events[event_id].get("active", False):
        await query.edit_message_text("❌ Event ended.", reply_markup=back_keyboard("menu_events"), parse_mode="HTML")
        return STATE_MAIN
    success, msg = DataManager.join_event(user.id, event_id)
    if not success:
        await query.edit_message_text(f"❌ {msg}", reply_markup=back_keyboard("menu_events"), parse_mode="HTML")
        return STATE_MAIN
    event = events[event_id]
    count = len(event.get("participants", []))
    await query.edit_message_text(
        f"🎉 <b>Joined!</b>\n\n📌 {event['name']}\n🎁 ₱{event['prize']} | 🏆 {event['max_winners']} winners\n"
        f"👥 Total joined: {count}\n⏰ Ends: {event['ends_at'][:19]}\n\nGood luck! 🍀",
        reply_markup=back_keyboard("menu_events"), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_MAIN

async def menu_redeem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(f"{get_premium_emoji_html('alien')}<b>Redeem Voucher for free peso, no code? wait for drop here @ziachannel and @ziasecondch</b>\n\nEnter code: {get_premium_emoji_html('box')}", reply_markup=back_keyboard(), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_REDEEM_VOUCHER

async def process_redeem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    code = update.message.text.strip().upper()
    vouchers = DataManager.get_vouchers()
    if code not in vouchers:
        await update.message.reply_text("❌ Invalid code.", reply_markup=back_keyboard())
        await send_premium_sticker(context, update.effective_chat.id)
        await send_animated_emoji(context, update.effective_chat.id)
        return STATE_MAIN
    v = vouchers[code]
    if v["uses"] >= v["max_uses"]:
        await update.message.reply_text("❌ Max uses reached.", reply_markup=back_keyboard())
        await send_premium_sticker(context, update.effective_chat.id)
        await send_animated_emoji(context, update.effective_chat.id)
        return STATE_MAIN
    if str(user.id) in v.get("used_by", []):
        await update.message.reply_text("❌ Already used.", reply_markup=back_keyboard())
        await send_premium_sticker(context, update.effective_chat.id)
        await send_animated_emoji(context, update.effective_chat.id)
        return STATE_MAIN
    user_data = DataManager.get_user(user.id)
    user_data["balance"] += v["amount"]
    DataManager.update_user(user.id, user_data)
    v["uses"] += 1
    v.setdefault("used_by", []).append(str(user.id))
    DataManager.save_vouchers(vouchers)
    await update.message.reply_text(f"✅ Redeemed!\n🎟️ {code}\n💰 +₱{v['amount']}\n💎 Balance: ₱{user_data['balance']}", reply_markup=back_keyboard(), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_MAIN

async def menu_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    text = (f"{get_premium_emoji_html('wave')} <b>Help</b>\n\n{get_premium_emoji_html('crown')} Generate - Buy accounts\n{get_premium_emoji_html('hourglass')} Balance - Check balance\n.{get_premium_emoji_html('star')} Add Balance - GCash payment\n{get_premium_emoji_html('lock')} Redeem - Voucher codes\n{get_premium_emoji_html('heart')} Referral - Earn points\n. {get_premium_emoji_html('alien')} Events - Join & win!\n{get_premium_emoji_html('warning')} History - Past purchases\n\n{get_premium_emoji_html('warning')} All accounts are UNCHECKED we don't verify if it's banned or not.")
    await query.edit_message_text(text, reply_markup=back_keyboard(), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_MAIN

async def menu_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("🔐 <b>Admin Panel</b>", reply_markup=admin_keyboard(), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_ADMIN_MENU

async def admin_add_stock(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    buttons = [[InlineKeyboardButton(f"{info['emoji']} {info['name']}", callback_data=f"admin_stock_{code}")] for code, info in GAMES.items()]
    buttons.append([InlineKeyboardButton("🔙 Back", callback_data="menu_admin")])
    await query.edit_message_text("📥 <b>Add Stock</b>", reply_markup=InlineKeyboardMarkup(buttons), parse_mode="HTML")
    return STATE_ADMIN_SELECT_GAME

async def admin_select_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    game_code = query.data.replace("admin_stock_", "")
    context.user_data["admin_stock_game"] = game_code
    if game_code == "codm":
        buttons = [[InlineKeyboardButton(f"{ti['emoji']} {ti['label']}", callback_data=f"admin_stock_tier_{tk}")] for tk, ti in CODM_TIERS.items()]
        buttons.append([InlineKeyboardButton("🔙 Back", callback_data="menu_admin")])
        await query.edit_message_text("📥 <b>Add CODM Stock</b> - Select tier:", reply_markup=InlineKeyboardMarkup(buttons), parse_mode="HTML")
        return STATE_ADMIN_SELECT_GAME
    await query.edit_message_text(f"📥 <b>Add {GAMES[game_code]['name']} Stock</b>\n\nUpload .txt file:", reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
    return STATE_ADMIN_UPLOAD

async def admin_select_stock_tier(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    tier = query.data.replace("admin_stock_tier_", "")
    context.user_data["admin_stock_tier"] = tier
    await query.edit_message_text(f"📥 <b>Add CODM {CODM_TIERS[tier]['label']} Stock</b>\n\nUpload .txt file:", reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
    return STATE_ADMIN_UPLOAD

async def admin_upload_stock(update: Update, context: ContextTypes.DEFAULT_TYPE):
    game_code = context.user_data.get("admin_stock_game")
    tier = context.user_data.get("admin_stock_tier")
    if not update.message.document or not update.message.document.file_name.endswith('.txt'):
        await update.message.reply_text("❌ Upload a .txt file.")
        return STATE_ADMIN_UPLOAD
    temp = os.path.join(DATA_DIR, f"temp_{datetime.now().strftime('%H%M%S')}.txt")
    file = await update.message.document.get_file()
    await file.download_to_drive(temp)
    added = StockManager.add_stock_from_file(game_code, temp, tier)
    os.remove(temp)
    tier_text = f" ({CODM_TIERS[tier]['label']})" if tier else ""
    await update.message.reply_text(f"✅ Added {added} accounts!\n{GAMES[game_code]['emoji']} {GAMES[game_code]['name']}{tier_text}\n📦 Total: {StockManager.get_stock_count(game_code, tier)}", reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_ADMIN_MENU

async def admin_change_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    buttons = []
    for code, info in GAMES.items():
        if code == "codm":
            buttons.append([InlineKeyboardButton(f"{info['emoji']} {info['name']} (Tiers)", callback_data=f"price_game_{code}")])
        else:
            buttons.append([InlineKeyboardButton(f"{info['emoji']} {info['name']} - ₱{info['price']}", callback_data=f"price_{code}")])
    buttons.append([InlineKeyboardButton("🔙 Back", callback_data="menu_admin")])
    await query.edit_message_text("💰 <b>Change Price</b>", reply_markup=InlineKeyboardMarkup(buttons), parse_mode="HTML")
    return STATE_ADMIN_PRICE_GAME

async def admin_select_price_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    game_code = query.data.replace("price_game_", "")
    if game_code == "codm":
        await query.edit_message_text("💰 <b>Change CODM Price</b> - Select tier:", reply_markup=admin_price_tier_keyboard(), parse_mode="HTML")
        return STATE_ADMIN_PRICE_TIER_SELECT
    context.user_data["price_game"] = game_code
    await query.edit_message_text(f"💰 <b>Change {GAMES[game_code]['name']} Price</b>\n\nCurrent: ₱{GAMES[game_code]['price']}\n\nEnter new price:", reply_markup=back_keyboard("admin_change_price"), parse_mode="HTML")
    return STATE_ADMIN_PRICE_SET

async def admin_select_price_tier(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    tier = query.data.replace("price_tier_", "")
    context.user_data["price_tier"] = tier
    await query.edit_message_text(f"💰 <b>Change CODM {CODM_TIERS[tier]['label']} Price</b>\n\nCurrent: ₱{CODM_TIERS[tier]['price']}\n\nEnter new price:", reply_markup=back_keyboard("admin_change_price"), parse_mode="HTML")
    return STATE_ADMIN_PRICE_TIER_SET

async def admin_set_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        new_price = int(update.message.text.strip())
        if new_price < 1:
            raise ValueError
    except ValueError:
        await update.message.reply_text("❌ Invalid price.")
        return STATE_ADMIN_PRICE_SET
    game_code = context.user_data.get("price_game")
    GAMES[game_code]["price"] = new_price
    await update.message.reply_text(f"✅ Updated!\n{GAMES[game_code]['emoji']} {GAMES[game_code]['name']}\n💰 ₱{new_price}", reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_ADMIN_MENU

async def admin_set_tier_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        new_price = int(update.message.text.strip())
        if new_price < 1:
            raise ValueError
    except ValueError:
        await update.message.reply_text("❌ Invalid price.")
        return STATE_ADMIN_PRICE_TIER_SET
    tier = context.user_data.get("price_tier")
    CODM_TIERS[tier]["price"] = new_price
    await update.message.reply_text(f"{get_premium_emoji_html('crown')} Updated!\n{get_premium_emoji_html('poo')} CODM {CODM_TIERS[tier]['label']}\n{get_premium_emoji_html('trophy')} ₱{new_price}", reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_ADMIN_MENU

async def admin_voucher(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("🎟️ <b>Create Voucher</b>\n\nFormat: <code>CODE AMOUNT MAX_USES</code>\nExample: <code>ZIA100 100 5</code>", reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
    return STATE_ADMIN_VOUCHER

async def admin_create_voucher(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        parts = update.message.text.strip().split()
        code, amount, max_uses = parts[0].upper(), int(parts[1]), int(parts[2])
    except:
        await update.message.reply_text("❌ Invalid format.", reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
        return STATE_ADMIN_MENU
    vouchers = DataManager.get_vouchers()
    vouchers[code] = {"amount": amount, "max_uses": max_uses, "uses": 0, "created": str(datetime.now()), "used_by": []}
    DataManager.save_vouchers(vouchers)
    await update.message.reply_text(f"✅ Voucher Created!\n🎟️ {code}\n💰 ₱{amount}\n📊 {max_uses} uses", reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_ADMIN_MENU

async def admin_view_stock(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    text = "📊 <b>Stock</b>\n\n"
    total = 0
    for code, info in GAMES.items():
        if code == "codm":
            text += f"{info['emoji']} <b>{info['name']}</b>\n"
            for tk, ti in CODM_TIERS.items():
                stock = StockManager.get_stock_count(code, tk)
                text += f"  {ti['emoji']} {ti['label']}: <b>{stock}</b> (₱{ti['price']})\n"
                total += stock
        else:
            stock = StockManager.get_stock_count(code)
            text += f"{info['emoji']} {info['name']}: <b>{stock}</b> (₱{info['price']})\n"
            total += stock
    text += f"\n📦 Total: <b>{total}</b>"
    await query.edit_message_text(text, reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
    return STATE_ADMIN_MENU

async def admin_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("📢 <b>Broadcast</b>\n\nSend message:", reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
    return STATE_ADMIN_BROADCAST

async def process_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    users = DataManager.get_all_users()
    msg = update.message.text
    sent, failed = 0, 0
    for uid in users:
        if DataManager.is_banned(int(uid)):
            continue
        try:
            await context.bot.send_message(int(uid), f"📢 <b>Announcement</b>\n\n{msg}", parse_mode="HTML")
            sent += 1
        except:
            failed += 1
    await update.message.reply_text(f"✅ Sent: {sent}\n❌ Failed: {failed}", reply_markup=back_keyboard("menu_admin"))
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_ADMIN_MENU

async def admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    users = DataManager.get_all_users()
    history = DataManager.load_json(HISTORY_FILE, [])
    vouchers = DataManager.get_vouchers()
    referrals = DataManager.get_referrals()
    bans = DataManager.get_bans()
    revenue = sum(h["amount"] for h in history)
    active_vouchers = sum(1 for v in vouchers.values() if v["uses"] < v["max_uses"])
    total_refs = sum(len(r.get("referrals", [])) for r in referrals.values())
    total_pts = sum(r.get("points", 0) for r in referrals.values())
    text = (f"👥 <b>Stats</b>\n\n📊 Users: {len(users)}\n📦 Sales: {len(history)}\n💰 Revenue: ₱{revenue}\n"
            f"🎟️ Vouchers: {active_vouchers}\n👥 Refs: {total_refs}\n⭐ Points: {total_pts}\n"
            f"🚫 Banned: {len(bans.get('banned', []))}\n🎉 Events: {len(DataManager.get_active_events(context))}")
    await query.edit_message_text(text, reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
    return STATE_ADMIN_MENU

async def admin_ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("🚫 <b>Ban User</b>\n\nFormat: <code>USER_ID REASON</code>\nExample: <code>123456789 Spam</code>", reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
    return STATE_ADMIN_BAN

async def process_ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        parts = update.message.text.strip().split(maxsplit=1)
        user_id = int(parts[0])
        reason = parts[1] if len(parts) > 1 else "No reason"
    except:
        await update.message.reply_text("❌ Invalid format.", reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
        return STATE_ADMIN_MENU
    if user_id in ADMIN_IDS:
        await update.message.reply_text("❌ Can't ban admin!", reply_markup=back_keyboard("menu_admin"))
        return STATE_ADMIN_MENU
    if DataManager.ban_user(user_id, reason):
        await update.message.reply_text(f"🚫 Banned {user_id}\n📝 {reason}", reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
        try:
            await context.bot.send_message(user_id, f"🚫 <b>Banned!</b>\nReason: {reason}", parse_mode="HTML")
        except:
            pass
    else:
        await update.message.reply_text("❌ Already banned.", reply_markup=back_keyboard("menu_admin"))
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_ADMIN_MENU

async def admin_unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    bans = DataManager.get_bans()
    banned = bans.get("banned", [])
    if not banned:
        await query.edit_message_text("✅ No banned users.", reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
        return STATE_ADMIN_MENU
    text = "📋 <b>Banned Users</b>\n\n"
    for uid in banned:
        text += f"🆔 <code>{uid}</code> — {bans.get('reasons', {}).get(uid, 'No reason')}\n"
    text += "\nSend ID to unban:"
    await query.edit_message_text(text, reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
    return STATE_ADMIN_UNBAN

async def process_unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user_id = int(update.message.text.strip())
    except:
        await update.message.reply_text("❌ Invalid ID.", reply_markup=back_keyboard("menu_admin"))
        return STATE_ADMIN_MENU
    if DataManager.unban_user(user_id):
        await update.message.reply_text(f"✅ Unbanned {user_id}", reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
        try:
            await context.bot.send_message(user_id, "✅ <b>Unbanned!</b> You can use the bot again.", parse_mode="HTML")
        except:
            pass
    else:
        await update.message.reply_text("❌ Not banned.", reply_markup=back_keyboard("menu_admin"))
    await send_premium_sticker(context, update.effective_chat.id)
    await send_animated_emoji(context, update.effective_chat.id)
    return STATE_ADMIN_MENU

# ============ EVENT ADMIN HANDLERS ============
async def admin_event(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "🎉 <b>Create Event - Step 1/5</b>\n\nEnter <b>Event Name</b>:",
        reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
    return STATE_ADMIN_EVENT_NAME

async def process_event_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["event_name"] = update.message.text.strip()
    await update.message.reply_text(
        "🎉 <b>Step 2/5</b>\n\nEnter <b>Prize Amount (₱)</b>:",
        reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
    return STATE_ADMIN_EVENT_PRIZE

async def process_event_prize(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        prize = float(update.message.text.strip())
        if prize < 1:
            raise ValueError
    except ValueError:
        await update.message.reply_text("❌ Minimum ₱1.")
        return STATE_ADMIN_EVENT_PRIZE
    context.user_data["event_prize"] = prize
    await update.message.reply_text(
        "🎉 <b>Step 3/5</b>\n\nEnter <b>Number of Winners</b>:",
        reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
    return STATE_ADMIN_EVENT_WINNERS

async def process_event_winners(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        max_winners = int(update.message.text.strip())
        if max_winners < 1:
            raise ValueError
    except ValueError:
        await update.message.reply_text("❌ Minimum 1 winner.")
        return STATE_ADMIN_EVENT_WINNERS
    context.user_data["event_max_winners"] = max_winners
    await update.message.reply_text(
        "🎉 <b>Step 4/5</b>\n\nEnter <b>Duration Number</b> (e.g. 24):",
        reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
    return STATE_ADMIN_EVENT_DURATION

async def process_event_duration(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        duration_value = int(update.message.text.strip())
        if duration_value < 1:
            raise ValueError
    except ValueError:
        await update.message.reply_text("❌ Minimum 1.")
        return STATE_ADMIN_EVENT_DURATION
    context.user_data["event_duration_value"] = duration_value
    buttons = [
        [InlineKeyboardButton("⏱️ Seconds", callback_data="dur_seconds")],
        [InlineKeyboardButton("⏱️ Minutes", callback_data="dur_minutes")],
        [InlineKeyboardButton("⏱️ Hours", callback_data="dur_hours")],
        [InlineKeyboardButton("📅 Days", callback_data="dur_days")],
        [InlineKeyboardButton("📅 Weeks", callback_data="dur_weeks")],
    ]
    await update.message.reply_text(
        "🎉 <b>Step 5/5</b>\n\nSelect <b>Duration Unit</b>:",
        reply_markup=InlineKeyboardMarkup(buttons), parse_mode="HTML")
    return STATE_ADMIN_EVENT_DURATION_UNIT

async def process_event_duration_unit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    unit = query.data.replace("dur_", "")
    name = context.user_data.get("event_name")
    prize = context.user_data.get("event_prize")
    max_winners = context.user_data.get("event_max_winners")
    duration_value = context.user_data.get("event_duration_value")
    event_id = f"evt_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    event = DataManager.create_event(event_id, name, prize, duration_value, unit, max_winners)
    users = DataManager.get_all_users()
    sent, failed = 0, 0
    broadcast = (
        f"🎉 <b>NEW EVENT!</b>\n\n"
        f"📌 <b>{event['name']}</b>\n"
        f"⏰ Duration: {event['duration_value']} {event['duration_unit']}\n"
        f"🎁 Prize: ₱{event['prize']} each\n"
        f"🏆 Winners: {event['max_winners']}\n\n"
        f"💡 Join for a chance to win!\n"
        f"Winners randomly chosen when event ends!")
    for uid in users:
        if DataManager.is_banned(int(uid)):
            continue
        try:
            await context.bot.send_message(
                int(uid), broadcast,
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🎉 Join Event", callback_data=f"join_event_{event_id}")]]),
                parse_mode="HTML")
            sent += 1
        except:
            failed += 1
    await query.edit_message_text(
        f"✅ <b>Event Created!</b>\n\n"
        f"📌 {event['name']}\n"
        f"🎁 ₱{event['prize']} | 🏆 {event['max_winners']} winners\n"
        f"⏰ {event['duration_value']} {event['duration_unit']}\n"
        f"📤 Sent to: {sent} | ❌ Failed: {failed}\n\n"
        f"Winners auto-picked when time is up!",
        reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
    await send_premium_sticker(context, query.message.chat_id)
    await send_animated_emoji(context, query.message.chat_id)
    return STATE_ADMIN_MENU

async def admin_view_events(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    events = DataManager.get_events()
    if not events:
        await query.edit_message_text("📋 No events.", reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
        return STATE_ADMIN_MENU
    text = "📋 <b>Events</b>\n\n"
    for eid, event in events.items():
        status = "🟢 Active" if event.get("active", False) else "🔴 Ended"
        participants = len(event.get("participants", []))
        winners = event.get("winners", [])
        winners_text = " | ".join([f"<code>{w}</code>" for w in winners]) if winners else "None"
        text += (f"📌 <b>{event['name']}</b> ({status})\n"
                 f"🆔 <code>{eid}</code>\n"
                 f"⏰ {event['duration_value']} {event['duration_unit']}\n"
                 f"🎁 ₱{event['prize']} | 🏆 {event['max_winners']} winners\n"
                 f"👥 Joined: {participants}\n"
                 f"🏆 Winners: {winners_text}\n\n")
    await query.edit_message_text(text, reply_markup=back_keyboard("menu_admin"), parse_mode="HTML")
    return STATE_ADMIN_MENU

# ============ INLINE APPROVE/DECLINE ============
async def inline_approve(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id not in ADMIN_IDS:
        await query.edit_message_text("❌ Unauthorized.")
        return
    data = query.data.replace("approve_", "").split("_")
    target_id, amount = int(data[0]), int(data[1])
    user_data = DataManager.get_user(target_id)
    user_data["balance"] += amount
    DataManager.update_user(target_id, user_data)
    DataManager.process_referral_purchase(target_id, amount)
    pending = DataManager.get_pending()
    if str(target_id) in pending:
        del pending[str(target_id)]
        DataManager.save_pending(pending)
    await context.bot.send_message(
        target_id,
        f"✅ <b>Payment Approved!</b>\n\n💰 +₱{amount}\n💎 Balance: ₱{user_data['balance']}",
        parse_mode="HTML")
    await send_premium_sticker(context, target_id)
    await send_animated_emoji(context, target_id)
    await query.edit_message_text(f"✅ Approved ₱{amount} for {target_id}")

async def inline_decline(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id not in ADMIN_IDS:
        await query.edit_message_text("❌ Unauthorized.")
        return
    target_id = int(query.data.replace("decline_", ""))
    pending = DataManager.get_pending()
    if str(target_id) in pending:
        del pending[str(target_id)]
        DataManager.save_pending(pending)
    await context.bot.send_message(target_id, "❌ Payment declined. Contact admin.")
    await query.edit_message_text(f"❌ Declined {target_id}")

# ============ CALLBACK ROUTER ============
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    if data.startswith("approve_"):
        return await inline_approve(update, context)
    elif data.startswith("decline_"):
        return await inline_decline(update, context)
    elif data == "menu_generate":
        return await menu_generate(update, context)
    elif data == "menu_balance":
        return await menu_balance(update, context)
    elif data == "menu_add_balance":
        return await menu_add_balance(update, context)
    elif data == "menu_history":
        return await menu_history(update, context)
    elif data == "menu_redeem":
        return await menu_redeem(update, context)
    elif data == "menu_help":
        return await menu_help(update, context)
    elif data == "menu_referral":
        return await menu_referral(update, context)
    elif data == "menu_events":
        return await menu_events(update, context)
    elif data == "menu_admin":
        return await menu_admin(update, context)
    elif data == "back_main":
        return await start(update, context)
    elif data == "admin_add_stock":
        return await admin_add_stock(update, context)
    elif data == "admin_change_price":
        return await admin_change_price(update, context)
    elif data == "admin_voucher":
        return await admin_voucher(update, context)
    elif data == "admin_view_stock":
        return await admin_view_stock(update, context)
    elif data == "admin_broadcast":
        return await admin_broadcast(update, context)
    elif data == "admin_stats":
        return await admin_stats(update, context)
    elif data == "admin_ban":
        return await admin_ban(update, context)
    elif data == "admin_unban":
        return await admin_unban(update, context)
    elif data == "admin_event":
        return await admin_event(update, context)
    elif data == "admin_view_events":
        return await admin_view_events(update, context)
    elif data.startswith("game_"):
        return await select_game(update, context)
    elif data.startswith("admin_stock_tier_"):
        return await admin_select_stock_tier(update, context)
    elif data.startswith("admin_stock_"):
        return await admin_select_game(update, context)
    elif data.startswith("price_game_"):
        return await admin_select_price_game(update, context)
    elif data.startswith("price_tier_"):
        return await admin_select_price_tier(update, context)
    elif data.startswith("price_"):
        return await admin_select_price_game(update, context)
    elif data.startswith("codm_tier_"):
        return await select_codm_tier(update, context)
    elif data.startswith("join_event_"):
        return await join_event_handler(update, context)
    elif data.startswith("dur_"):
        return await process_event_duration_unit(update, context)
    return STATE_MAIN

def main():
    logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
    application = Application.builder().token(BOT_TOKEN).build()
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            STATE_MAIN: [CallbackQueryHandler(button_handler)],
            STATE_GENERATE_GAME: [CallbackQueryHandler(button_handler)],
            STATE_GENERATE_AMOUNT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, process_generate_amount),
                CallbackQueryHandler(button_handler)],
            STATE_ADD_BALANCE_AMOUNT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, process_add_balance_amount),
                CallbackQueryHandler(button_handler)],
            STATE_ADD_BALANCE_RECEIPT: [
                MessageHandler(filters.PHOTO, process_receipt),
                CallbackQueryHandler(button_handler)],
            STATE_REDEEM_VOUCHER: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, process_redeem),
                CallbackQueryHandler(button_handler)],
            STATE_HELP: [CallbackQueryHandler(button_handler)],
            STATE_REFERRAL: [CallbackQueryHandler(button_handler)],
            STATE_EVENT_JOIN: [CallbackQueryHandler(button_handler)],
            STATE_CODM_TIER: [CallbackQueryHandler(button_handler)],
            STATE_ADMIN_MENU: [CallbackQueryHandler(button_handler)],
            STATE_ADMIN_SELECT_GAME: [CallbackQueryHandler(button_handler)],
            STATE_ADMIN_UPLOAD: [
                MessageHandler(filters.Document.ALL, admin_upload_stock),
                CallbackQueryHandler(button_handler)],
            STATE_ADMIN_PRICE_GAME: [CallbackQueryHandler(button_handler)],
            STATE_ADMIN_PRICE_SET: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_set_price),
                CallbackQueryHandler(button_handler)],
            STATE_ADMIN_PRICE_TIER_SELECT: [CallbackQueryHandler(button_handler)],
            STATE_ADMIN_PRICE_TIER_SET: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_set_tier_price),
                CallbackQueryHandler(button_handler)],
            STATE_ADMIN_VOUCHER: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_create_voucher),
                CallbackQueryHandler(button_handler)],
            STATE_ADMIN_BROADCAST: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, process_broadcast),
                CallbackQueryHandler(button_handler)],
            STATE_ADMIN_BAN: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, process_ban),
                CallbackQueryHandler(button_handler)],
            STATE_ADMIN_UNBAN: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, process_unban),
                CallbackQueryHandler(button_handler)],
            STATE_ADMIN_EVENT_NAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, process_event_name),
                CallbackQueryHandler(button_handler)],
            STATE_ADMIN_EVENT_PRIZE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, process_event_prize),
                CallbackQueryHandler(button_handler)],
            STATE_ADMIN_EVENT_WINNERS: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, process_event_winners),
                CallbackQueryHandler(button_handler)],
            STATE_ADMIN_EVENT_DURATION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, process_event_duration),
                CallbackQueryHandler(button_handler)],
            STATE_ADMIN_EVENT_DURATION_UNIT: [
                CallbackQueryHandler(process_event_duration_unit)],
        },
        fallbacks=[CommandHandler("start", start)],
    )
    application.add_handler(conv_handler)
    print("🤖 Bot started! Press Ctrl+C to stop.")
    application.run_polling()

if __name__ == "__main__":
    main()
