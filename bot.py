from modules.db_write import *
from modules.db_read import *
from modules.classes import *
import json, subprocess , routeros_api, asyncio, os, logging, threading, requests
from datetime import *
from dotenv import load_dotenv

from telegram import (
  ForceReply,
  Update,
  ReplyKeyboardMarkup,
  KeyboardButton,
  InlineKeyboardButton,
  InlineKeyboardMarkup, 
)

from telegram.ext import (
  Application,
  CommandHandler,
  ContextTypes,
  MessageHandler,
  filters,
  ConversationHandler,
  CallbackQueryHandler
)

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ROUTER_IP = os.getenv("ROUTER_IP")
ROUTER_USER = os.getenv("ROUTER_USER")
ROUTER_PASSWORD = os.getenv("ROUTER_PASSWORD")
LOG_GROUP_ID = os.getenv("LOG_GROUP_ID")
AUTHOR_ID = os.getenv("AUTHOR_ID")

init_db()

init_author(AUTHOR_ID)

logging.basicConfig(
  format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
  level=logging.INFO
)
logging.getLogger("httpx")

logger = logging.getLogger(__name__)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
  user = update.effective_user
  keyboard = [
    ["IP السيرفر", "fastfetch"],
    ["Speedtest", "إدارة البطاقات"],
    ["إضافة Admin", "إضافة مشترك"]
  ]
  reply_markup = ReplyKeyboardMarkup(
    keyboard,
    resize_keyboard=True,
    one_time_keyboard=True,
    input_field_placeholder="اختر من القائمة"
  )
  await update.message.reply_markdown(
    f"مرحباً {user.mention_markdown()}!\n\nاختر من القائمة:",
    # reply_markup=reply_markup
  )
  # return START_CHOOSE

def main():
  application = Application.builder().token(BOT_TOKEN).build()
  application.add_handler(CommandHandler("start", start))
  application.run_polling()
if __name__ == '__main__':
  main()