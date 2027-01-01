import json
from .db_read import get_user_by_id, user_has_subscriptions, get_user_subscriptions_by_user_id
from telegram import (
  InlineKeyboardButton,
)

def get_keyboard(command, user_id):
  user = get_user_by_id(user_id)
  if not user:
    return []
  keyboards = {
    "start": {
      "author": [
        ["فتح سرعة","قطع بطاقة منزلية"],
        ["إضافة مستخدم"],
        ["منح مستخدم صلاحية فتح سرعة"],
        # ["speedtest", "fastfetch"],
      ],
      "admin": [
        ["فتح سرعة","قطع بطاقة منزلية"],
        ["إضافة مستخدم"],
        ["منح مستخدم صلاحية فتح سرعة"],
        # ["speedtest"],
      ],
      "worker": [
        ["قطع بطاقة", "فتح سرعة"] if user_has_subscriptions(user_id) else ["قطع بطاقة منزلية"],
      ],
      "customer": [
        ["فتح سرعة"],
        ["قطع بطاقة منزلية"],
      ] if user_has_subscriptions(user_id) else [["إضافة اشتراك"]],
    },
    "add_user_type": {
      "author": [
        [InlineKeyboardButton("مشرف", callback_data="admin")],
        [InlineKeyboardButton("عامل", callback_data="worker")],
        [InlineKeyboardButton("مشترك", callback_data="customer")]
      ],
      "admin": [
        [InlineKeyboardButton("عامل", callback_data="worker")],
        [InlineKeyboardButton("مشترك", callback_data="customer")]
      ],      
    },
    "open_speed_subscriptions_list": {
     "worker" : [
        [InlineKeyboardButton(f"{s['type']} • {s['username']}", callback_data=f"{s['id']}")] for s in get_user_subscriptions_by_user_id(user_id)
      ],
     "customer" : [
        [InlineKeyboardButton(f"{s['type']} • {s['username']}", callback_data=f"{s['id']}")] for s in get_user_subscriptions_by_user_id(user_id)
      ],
    },
  }
  return keyboards[command][user['type']]