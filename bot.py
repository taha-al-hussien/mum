from modules.db_write import *
from modules.db_read import *
from modules.classes import *
from modules.keyboards import *
from modules.router_api_functions import *
from datetime import *
import json, subprocess , routeros_api
import asyncio, os, logging, threading
import requests, asyncio, json, time, html
import routeros_api
from datetime import datetime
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
  CallbackQueryHandler,
)

from telegram.constants import (
  ParseMode
)

from telegram.error import TelegramError
from telegram.helpers import escape_markdown
from warnings import filterwarnings
from telegram.warnings import PTBUserWarning

filterwarnings("ignore", message=r".*CallbackQueryHandler", category=PTBUserWarning)

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ROUTER_IP = os.getenv("ROUTER_IP")
ROUTER_USER = os.getenv("ROUTER_USER")
ROUTER_PASSWORD = os.getenv("ROUTER_PASSWORD")
LOG_GROUP_ID = os.getenv("LOG_GROUP_ID")
AUTHOR_ID = os.getenv("AUTHOR_ID")

init_db()

init_author(AUTHOR_ID)

def is_author(user_id): return user_id == int(AUTHOR_ID)

def get_admins_with_author():
  admins = get_users_table({"type": "admin"})
  admins.append({"tg_id": AUTHOR_ID})
  return admins


def time_delta_to_midnight():
  today_date = datetime.now()
  tomorrow = today_date + timedelta(days=1)
  midnght_date = datetime(tomorrow.year, tomorrow.month, tomorrow.day, 0,0,0,0)
  time_delta_to_midnight = midnght_date - today_date
  return time_delta_to_midnight

def time_delta_to_8_am():
  now = datetime.now()
  the_8_am = now.replace(hour=8, minute=0, second=0, microsecond=0)
  if now >= the_8_am:
    the_8_am += timedelta(days=1)
  return the_8_am - now

logging.basicConfig(
  format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
  level=logging.INFO
)
logging.getLogger("httpx")

logger = logging.getLogger("httpx").setLevel(logging.WARNING)

# def filter_users(func):
#   async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     user_id = update.effective_user.id
#     user = get_user_by_id(user_id)
#     # if is_author()
#     user_type = get_user_type(user_id)
#     if user_type == None:
#       return ConversationHandler.END
#     elif user_type == "customer":
#       now = datetime.now()
#       log_last_use(user_id, now.strftime("%Y-%m-%d %H:%M:%S"))
#       if now.hour > 8:
#         await update.message.reply_text("لا يمكنك استخدام البوت بعد الساعة 8 صباحاً.")
#       else:
#         username_in_router = get_username_in_router(user_id)
#         user_queues = get_queues(username_in_router)
#         try:
#           await asyncio.to_thread(open_speed, user_queues[0])
#           await update.message.reply_text("تم فتح السرعة.")
#         except:
#           if is_pppoe_active(username_in_router) or is_hotspot_active(username_in_router):
#             await update.message.reply_text("تم فتح السرعة مسبقاً.")
#           else:
#             await update.message.reply_text("الراوتر/البطاقة غير متصل بالشبكة.")
#     else:
#       now = datetime.now()
#       log_last_use(user_id, now.strftime("%Y-%m-%d %H:%M:%S"))
#       return await func(update, context)
#   return wrapper

# def promeisions_gaurd(func):
#   async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     user_id = update.effective_user.id
#     user = get_user_by_id(user_id)

#     user_type = get_user_type(user_id)
#     if user_type == None:
#       return ConversationHandler.END
#     elif user_type == "customer":
#       now = datetime.now()
#       log_last_use(user_id, now.strftime("%Y-%m-%d %H:%M:%S"))
#       if now.hour > 8:
#         await update.message.reply_text("لا يمكنك استخدام البوت بعد الساعة 8 صباحاً.")
#       else:
#         username_in_router = get_username_in_router(user_id)
#         user_queues = get_queues(username_in_router)
#         try:
#           await asyncio.to_thread(open_speed, user_queues[0])
#           await update.message.reply_text("تم فتح السرعة.")
#         except:
#           if is_pppoe_active(username_in_router) or is_hotspot_active(username_in_router):
#             await update.message.reply_text("تم فتح السرعة مسبقاً.")
#           else:
#             await update.message.reply_text("الراوتر/البطاقة غير متصل بالشبكة.")
#     else:
#       now = datetime.now()
#       log_last_use(user_id, now.strftime("%Y-%m-%d %H:%M:%S"))
#       return await func(update, context)
#   return wrapper

def get_router_api():
  connection = routeros_api.RouterOsApiPool (
    host=ROUTER_IP,
    username = ROUTER_USER,
    password = ROUTER_PASSWORD,
    plaintext_login=True,
    use_ssl=False,
    ssl_verify=False,
    ssl_verify_hostname=False
  )
  return connection.get_api()

class Router:
  def __init__(self):
    self.pool = None
    self.lock = threading.Lock()

  def get_resource(self, path):
    return Resource(self, path)

  def call(self, path, method, *args, **kwargs):
    with self.lock:
      for attempt in (1, 2):
        try:
          if self.pool is None:
            self.pool = routeros_api.RouterOsApiPool(
              host=ROUTER_IP, username=ROUTER_USER,
              password=ROUTER_PASSWORD, plaintext_login=True)
          resource = self.pool.get_api().get_resource(path)
          return getattr(resource, method)(*args, **kwargs)
        except (OSError, routeros_api.exceptions.RouterOsApiConnectionError):
          try:
            self.pool.disconnect()
          except Exception:
            pass
          self.pool = None
          if attempt == 2:
            raise

class Resource:
  def __init__(self, router, path):
    self.router, self.path = router, path

  def __getattr__(self, method):
    return lambda *a, **kw: self.router.call(self.path, method, *a, **kw)


n = 19
ADMIN_ADDING_USERNAME_TO_OPEN_SPEED, ADMIN_ADDIN_USER_TYPE_TO_OPEN_SPEED, SELECT_SUBSCRIPTION_TYPE, SELECT_SUBSCRIPTION_USER_NAME, SELECT_USER_ID_TO_ADD_SUBSCRIPTION, LIST_SUBSCRIPTIONS_TO_GIVE_USER_OPEN_SPEED_PROMISION, CHOOSE_FROM_SUBSCRIPTIONS, ADD_CUSTOMER_SUBSCRIPTION_TYPE, ADD_CUSTOMER_SUBSCRIPTION_USERNAME, MANAGE_CARDS_CHOOSE, MANAGE_CARDS, OPEN_SPEED, START_CHOOSE, OPEN_SPEED_OR_TO_MID_NIGHT_CHOOSE, LIST_USERS_AND_CHOOSE_ONE, ADD_ADMIN, ADD_CUSTOMER_ROUTER_USERNAME, ADD_USER_ID, ADD_USER_TYPE = range(n)
USERS_TYPES = {
  "author": { 
    "ar_name": "مالك",
    "promisions": []
  },
  "admin": { 
    "ar_name": "مشرف",
    "promisions": []
  },
  "worker": { 
    "ar_name": "عامل",
    "promisions": []
  },
  "customer": { 
    "ar_name": "مشترك",
    "promisions": []
  }
}

async def main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None: 
  if update.message.text == 'القائمة الرئيسية':
    start(update, context)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:    
  user = update.effective_user
  keyboard = get_keyboard("start", user.id)
  reply_markup = ReplyKeyboardMarkup(
    keyboard,
    resize_keyboard=True,
    one_time_keyboard=True,
    input_field_placeholder="اختر من القائمة"
  )
  if keyboard:
    await update.message.reply_markdown(
      f"مرحباً {user.mention_markdown()}!\n\nاختر من القائمة:",
      reply_markup=reply_markup
    )
    return START_CHOOSE
  else:
    await context.bot.send_message(
      AUTHOR_ID,
      f"المستخدم {escape_markdown(user.username or '', version=2)} {user.mention_markdown_v2()} صاحب الـid: `{user.id}` حاول استخدام البوت\\.\n"
      f"الرسالة المرسلة:",
      parse_mode=ParseMode.MARKDOWN_V2,
    )
    await update.message.forward(AUTHOR_ID)
    await update.message.reply_text("انگلع")
    await update.message.reply_sticker("CAACAgIAAxkBAAFZvqFrLmc6fKLDzQKwhxKCsgOL42sy4wACLEoAAiI8UEmsEo7RLsnISj0E")
    return ConversationHandler.END
    
async def handle_start_choose(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
  command = update.message.text
  user = update.effective_user
  if command == "speedtest":
    context.application.create_task(speedtest(update, context), update=update)
    return START_CHOOSE
  elif command == "fastfetch":
    context.application.create_task(get_fastfetch(update, context), update=update)
    return START_CHOOSE
  elif command == "إضافة مستخدم":
    context.user_data["new_user"] = {}
    keyboard = get_keyboard("add_user_type", update.effective_user.id)
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_markdown_v2(
      f"اختر نوع المستخدم: \n"
      f">مشرف • صلاحياته:\n" if is_author(update.effective_user.id) else ''
      f" dksldksld\n" if is_author(update.effective_user.id) else ''
      f">عامل • صلاحياته:\n"
      f" dksldksld\n"
      f">مشترك • صلاحياته:\n"
      f" dksldksld\n",
      reply_markup=reply_markup
    )
    return ADD_USER_TYPE
  elif command == "إضافة اشتراك":
    await update.message.reply_text("تواصل مع أحد المشرفين للحصول على صلاحيات فتح سرعة لاشتراكاتك.")
    admins = get_admins_with_author()
    for admin in admins:
      await context.bot.send_message(
        admin["tg_id"],
        f"المستخدم {escape_markdown(user.username or '', version=2)} {user.mention_markdown_v2()} صاحب الـid: `{user.id}` يريد إضافة اشتراك\\.\n"
        f"الرسالة المرسلة:",
        parse_mode=ParseMode.MARKDOWN_V2,
      )
    await update.message.forward(AUTHOR_ID)
    return START_CHOOSE
  elif command == "فتح سرعة":
    admins_ids = [int(a['tg_id']) for a in get_admins_with_author()]
    if user.id in admins_ids:
      context.user_data['admin_open_speed'] = {}
      keyboard = [
        [InlineKeyboardButton("pppoe", callback_data="pppoe"), InlineKeyboardButton("hotspot", callback_data="hotspot")]
      ]
      markup = InlineKeyboardMarkup(keyboard)
      await update.message.reply_text(
        f"اختر نوع الاشتراك: ",
        reply_markup=markup
      )
      return ADMIN_ADDIN_USER_TYPE_TO_OPEN_SPEED
    else:
      now = datetime.now()
      if now.hour > 8:
        await update.message.reply_text(
          "لا يمكنك فتح السرعة بعد الساعة 8 صباحاً.\n"
          f"يمكنك المحاولة بعد {str(time_delta_to_midnight()).split('.')[0]} ⌛"
          )
        return START_CHOOSE
      if user_has_subscriptions(update.effective_user.id):
        keyboard = get_keyboard("open_speed_subscriptions_list", update.effective_user.id)
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_markdown_v2(
          f"اختر الاشتراك لفتح السرعة:",
          reply_markup=reply_markup
        )
        return CHOOSE_FROM_SUBSCRIPTIONS
      else:
        await update.message.reply_text("تواصل مع أحد المشرفين للحصول على صلاحيات فتح سرعة لاشتراكاتك.")
        return START_CHOOSE
  elif command == "منح مستخدم صلاحية فتح سرعة":
    context.user_data["user_subscription"] = {}
    await update.message.reply_text("أرسل id المشترك:")
    return SELECT_USER_ID_TO_ADD_SUBSCRIPTION
  # elif command == "إدارة البطاقات":
  #   await manage_cards(update=update,context=context)
  #   return MANAGE_CARDS_CHOOSE
  # elif command == "إدارة البطاقات":
  #   await manage_cards(update=update,context=context)
  #   return MANAGE_CARDS_CHOOSE


def to_mbps(bandwidth: int) -> float:
  # bandwidth is in bytes per second
  return round(bandwidth * 8 / 1_000_000, 2)
  
async def speedtest(update: Update, context: ContextTypes.DEFAULT_TYPE):
  msg = await update.message.reply_text("يتم الفحص...")
  
  # asyncio subprocess, so the bot isn't frozen during the test
  process = await asyncio.create_subprocess_exec(
    "speedtest", "--accept-license", "--accept-gdpr",
    "-f", "jsonl", "--progress=yes",
    "--progress-update-interval=500",
    stdout=asyncio.subprocess.PIPE,
    stderr=asyncio.subprocess.STDOUT,
  )

  download = upload = None
  result = None
  last_edit = 0.0

  async for line in process.stdout:
    try:
      data = json.loads(line)
    except json.JSONDecodeError:
      continue

    kind = data.get("type")
    if kind == "result":
      result = data
      continue
    if kind not in ("download", "upload"):
      continue

    speed = to_mbps(data[kind]["bandwidth"])
    percent = int(data[kind].get("progress", 0) * 100)
    if kind == "download":
      download = speed
    else:
      upload = speed

    # Telegram rate-limits fast edits
    if time.monotonic() - last_edit < 1.5:
      continue
    last_edit = time.monotonic()

    text = f"يتم الفحص... {percent}%\nDownload ⬇️: `{download} Mbps`"
    if upload is not None:
      text += f"\nUpload ⬆️: `{upload} Mbps`"

    try:
      await msg.edit_text(text, parse_mode="Markdown")
    except TelegramError:
      pass  # a failed progress update shouldn't stop the test

  await process.wait()

  if result is None:
    await msg.edit_text("فشل الفحص ❌")
    return START_CHOOSE

  await msg.edit_text(
    "انتهى الفحص\n"
    f"Ping ⏱️: `{round(result['ping']['latency'])} ms`\n"
    f"Download ⬇️: `{to_mbps(result['download']['bandwidth'])} Mbps`\n"
    f"Upload ⬆️: `{to_mbps(result['upload']['bandwidth'])} Mbps`",
    parse_mode="Markdown",
  )
  return START_CHOOSE
   
FIELDS = {
  "OS": "🐧 OS",
  "Host": "💻 Device",
  "Kernel": "⚙️ Kernel",
  "Uptime": "⏱️ Uptime",
  "CPU": "🧠 CPU",
  "GPU": "🎮 GPU",
  "Memory": "📊 RAM",
  "Disk": "💾 Disk",
  "Local IP": "🌐 IP",
  "Battery": "🔋 Battery",
}
async def get_fastfetch(update: Update, context: ContextTypes.DEFAULT_TYPE):
  process = await asyncio.create_subprocess_exec(
    "fastfetch", "--logo", "none", "--pipe",
    stdout=asyncio.subprocess.PIPE,
  )
  output, _ = await process.communicate()

  lines = ["<b>🖥️ System Info</b>", ""]
  for line in output.decode(errors="replace").splitlines():
    key, sep, value = line.partition(": ")
    name = key.split(" (")[0]  # "Disk (/)" -> "Disk"
    if sep and name in FIELDS:
      value = html.escape(value)
      if name == "Local IP":
        value = value.split("/")
        value[0] = f"<code>{value[0]}</code>"
        value = " /".join(value)
      lines.append(f"<b>{FIELDS[name]}:</b> {value}")
  await update.message.reply_html("\n".join(lines))   

async def add_user_type(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
  query = update.callback_query
  await query.answer()
  user_type = query.data
  context.user_data["new_user"]["type"] = user_type
  await query.message.reply_text(f"أرسل id ال{USERS_TYPES[user_type]["ar_name"]}: ")
  return ADD_USER_ID
    
async def add_user_id(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
  telegram_id = update.message.text
  if not telegram_id.strip().isdigit():
    await update.message.reply_text("أدخل id صالح (أرقام فقط)!")
    return ADD_USER_ID
  context.user_data["new_user"]["tg_id"] = int(telegram_id)
  try:
    add_user(context.user_data["new_user"])
    await update.message.reply_markdown_v2(f"تمت إضافة ال{USERS_TYPES[context.user_data["new_user"]["type"]]["ar_name"]}  `{telegram_id}`")
  except ValueError:
    await update.message.reply_markdown_v2(f"المستخدم موجود مسبقاًَ\\.\n{USERS_TYPES[context.user_data["new_user"]["type"]]["ar_name"]}  [{telegram_id}](tg://user?id={telegram_id})")
  return START_CHOOSE
    
async def handle_select_user_id_to_add_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
  telegram_id = update.message.text
  if not telegram_id.strip().isdigit():
    await update.message.reply_text("أدخل id صالح (أرقام فقط)!")
    return SELECT_USER_ID_TO_ADD_SUBSCRIPTION
  context.user_data["user_subscription"]["user_id"] = telegram_id
  user = get_user_by_id(telegram_id)
  keyboard = [
    [InlineKeyboardButton("pppoe", callback_data="pppoe"), InlineKeyboardButton("hotspot", callback_data="hotspot")]
  ]
  markup = InlineKeyboardMarkup(keyboard)
  await update.message.reply_text(
    f"اختر نوع الاشتراك لإضافة لـ{USERS_TYPES[user["type"]]["ar_name"]} {telegram_id}: ",
    parse_mode=ParseMode.MARKDOWN_V2,
    reply_markup=markup
  )
  return SELECT_SUBSCRIPTION_TYPE

async def handle_select_user_type_to_add_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
  query = update.callback_query
  await query.answer()
  user_subscription_type = query.data
  context.user_data["user_subscription"]["type"] = user_subscription_type
  telegram_id = context.user_data["user_subscription"]["user_id"]
  user = get_user_by_id(telegram_id)
  await query.message.reply_text(
    f"أرسل username الاشتراك لإضافة لـ{USERS_TYPES[user["type"]]["ar_name"]} `{telegram_id}`: ",
    parse_mode=ParseMode.MARKDOWN_V2,
  )
  return SELECT_SUBSCRIPTION_USER_NAME

async def handle_select_subscription_user_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
  subscription_user_name = update.message.text
  if context.user_data["user_subscription"]["type"] == "pppoe":
    if not get_pppoe_users(api, subscription_user_name):
      await update.message.reply_text("اسم مستخدم pppoe غير موجود\ى أعد الإرسال.")
      return SELECT_SUBSCRIPTION_USER_NAME
  else:
    if not get_hotspot_users(api, subscription_user_name):
      await update.message.reply_text("اسم مستخدم pppoe غير موجود\ى أعد الإرسال.")
      return SELECT_SUBSCRIPTION_USER_NAME
  telegram_id = context.user_data["user_subscription"]["user_id"]
  context.user_data["user_subscription"]["username"] = subscription_user_name
  try:
    add_user_subscription(context.user_data["user_subscription"])
    user = get_user_by_id(context.user_data["user_subscription"]["user_id"])
    await update.message.reply_markdown_v2(f"تمت إضافة الاشتراك لل{USERS_TYPES[user['type']]["ar_name"]}  `{telegram_id}`")
    return START_CHOOSE
  except ValueError:
    real_user = get_user_by_id(get_tg_id_by_user_subscription(context.user_data["user_subscription"]["type"], subscription_user_name)[0])
    await update.message.reply_markdown_v2(f"الاشتراك موجود مسبقاًَ عند ال\\.\n{USERS_TYPES[real_user['type']]["ar_name"]}  `{real_user['tg_id']}`\nأرسل username آخر:")
    return SELECT_SUBSCRIPTION_USER_NAME

async def handle_select_subscription_to_open_speed(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
  query = update.callback_query
  await query.answer()
  # user_subscription_type, user_subscription_username = query.data
  s = get_user_subscriptions_by_id(int(query.data))
  if is_subscription_speed_opened(s['id']):
    await query.message.reply_text(f"{s['type']} • {s['username']} تم فتح السرعة مسبقاً.")
    return START_CHOOSE
  open_speed(api, s)
  await query.message.reply_text(f"{s['type']} • {s['username']} تم فتح السرعة.")
  # context.user_data["user_subscription"]["type"] = user_subscription_type
  # telegram_id = context.user_data["user_subscription"]["user_id"]
  # user = get_user_by_id(telegram_id)
  # await query.message.reply_text(
  #   f"أرسل username الاشتراك لإضافة لـ{USERS_TYPES[user["type"]]["ar_name"]} `{telegram_id}`: ",
  #   parse_mode=ParseMode.MARKDOWN_V2,
  # )
  # return SELECT_SUBSCRIPTION_USER_NAME
async def admin_adding_user_type_to_open_speed(update: Update, context: ContextTypes.DEFAULT_TYPE):
  query = update.callback_query
  await query.answer()
  context.user_data.setdefault("admin_open_speed", {})["type"] = query.data
  await query.message.reply_text("أرسل اسم المستخدم (أدخل 3 حروف على الأقل):")
  return ADMIN_ADDING_USERNAME_TO_OPEN_SPEED


MAX_ROWS = 5

def build_inline_keyboard(names, page_number):
  total_pages = (len(names) + MAX_ROWS - 1) // MAX_ROWS
  start_index = (page_number - 1) * MAX_ROWS
  keyboard = [
    [InlineKeyboardButton(f"👤 {name}", callback_data=f"select:{name}")]
    for name in names[start_index:start_index + MAX_ROWS]
  ]

  if total_pages > 1:
    footer = []
    if page_number > 1:
      footer.append(InlineKeyboardButton("السابق ⬅️", callback_data=f"move:{page_number - 1}"))
    footer.append(InlineKeyboardButton(str(page_number), callback_data="no_action"))
    if page_number < total_pages:
      footer.append(InlineKeyboardButton("التالي ➡️", callback_data=f"move:{page_number + 1}"))
    keyboard.append(footer)

  keyboard.append([InlineKeyboardButton("إعادة البحث 🔍", callback_data="research")])
  return keyboard


async def list_users_and_choose_one(update: Update, context: ContextTypes.DEFAULT_TYPE):
  query = update.callback_query
  await query.answer()

  if query.data == "no_action":
    return LIST_USERS_AND_CHOOSE_ONE
  if query.data == "research":
    await query.message.reply_text("أرسل اسم المستخدم (أدخل 3 حروف على الأقل):")
    return ADMIN_ADDING_USERNAME_TO_OPEN_SPEED

  action, value = query.data.split(":", 1)

  if action == "move":
    keyboard = build_inline_keyboard(context.user_data["targets_names_arr"], int(value))
    await query.edit_message_reply_markup(reply_markup=InlineKeyboardMarkup(keyboard))
    return LIST_USERS_AND_CHOOSE_ONE

  target = next((u for u in context.user_data["targets"] if u["name"] == value), None)
  if target is None:
    await query.message.reply_text("المستخدم غير موجود، أعد البحث.")
    return ADMIN_ADDING_USERNAME_TO_OPEN_SPEED

  context.user_data["target"] = target
  context.user_data["admin_open_speed"]["username"] = value
  open_speed(api, context.user_data["admin_open_speed"])
  await query.message.reply_text(f"{context.user_data["admin_open_speed"]['type']} • {context.user_data["admin_open_speed"]['username']} تم فتح السرعة.")
  await query.message.reply_text("مستخدم آخر\nأرسل اسم المستخدم (أدخل 3 حروف على الأقل):")
  return ADMIN_ADDING_USERNAME_TO_OPEN_SPEED

  # markup = InlineKeyboardMarkup([
  #   [InlineKeyboardButton("فتح سرعة الآن", callback_data="now")],
  #   [InlineKeyboardButton("فتح سرعة في ال 12 ليلاً", callback_data="midnight")],
  # ])
  # await query.message.reply_text(
  #   f"اسم المستخدم: {target['name']}\n"
  #   f"نوع الحساب: {target.get('service', 'hotspot')}",
  #   reply_markup=markup,
  # )
  # return OPEN_SPEED_OR_TO_MID_NIGHT_CHOOSE


async def handle_admin_adding_user_name_to_open_speed(update: Update, context: ContextTypes.DEFAULT_TYPE):
  user_name = update.message.text.strip()
  if len(user_name) < 3:
    await update.message.reply_text("أدخل 3 حروف على الأقل!")
    return ADMIN_ADDING_USERNAME_TO_OPEN_SPEED

  data = context.user_data["admin_open_speed"]
  targets = list(get_pppoe_users(api) if data["type"] == "pppoe" else get_hotspot_users(api))
  matched = [u["name"] for u in targets if user_name in u["name"]]

  if not matched:
    await update.message.reply_text("اسم مستخدم غير موجود.\nأعد الارسال.")
    return ADMIN_ADDING_USERNAME_TO_OPEN_SPEED

  if len(matched) == 1:
    data["username"] = matched[0]
    open_speed(api, data)
    await update.message.reply_text(f"{data['type']} • {data['username']} تم فتح السرعة.")
    await update.message.reply_text("مستخدم آخر\nأرسل اسم المستخدم (أدخل 3 حروف على الأقل):")
    return ADMIN_ADDING_USERNAME_TO_OPEN_SPEED

  context.user_data["targets"] = targets
  context.user_data["targets_names_arr"] = matched
  await update.message.reply_text(
    "نتائج البحث\nاختر من القائمة:",
    reply_markup=InlineKeyboardMarkup(build_inline_keyboard(matched, 1)),
  )
  return LIST_USERS_AND_CHOOSE_ONE


async def wakeup_users(application) -> None: 
  users_ids = [u['tg_id'] for u in get_users_table()]
  for id in users_ids:
    await application.bot.send_message(id, "تم تحديث البوت, اضغط /start لإعادة تشغيل البوت.")

def main():
  global api
  api = Router()
  # Add Bot Token
  application = Application.builder().post_init(wakeup_users).token(BOT_TOKEN).build()
    
  # Add Handlers
  # application.add_handler(CommandHandler("start", start))
  conv_handler = ConversationHandler(
    entry_points=[CommandHandler("start", start)],
    states={
      START_CHOOSE: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_start_choose)],
      ADD_USER_TYPE: [CallbackQueryHandler(add_user_type)],
      ADD_USER_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_user_id)],
      SELECT_USER_ID_TO_ADD_SUBSCRIPTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_select_user_id_to_add_subscription)],
      SELECT_SUBSCRIPTION_TYPE: [CallbackQueryHandler(handle_select_user_type_to_add_subscription)],
      SELECT_SUBSCRIPTION_USER_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_select_subscription_user_name)],
      CHOOSE_FROM_SUBSCRIPTIONS: [CallbackQueryHandler(handle_select_subscription_to_open_speed)],
      ADMIN_ADDIN_USER_TYPE_TO_OPEN_SPEED: [CallbackQueryHandler(admin_adding_user_type_to_open_speed)],
      ADMIN_ADDING_USERNAME_TO_OPEN_SPEED: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_admin_adding_user_name_to_open_speed)],
      LIST_USERS_AND_CHOOSE_ONE: [CallbackQueryHandler(list_users_and_choose_one)],
      
      # ADD_CUSTOMER_SUBSCRIPTION_USERNAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_customer_router_username)],
      # MANAGE_CARDS: [MessageHandler(filters.TEXT & ~filters.COMMAND, manage_cards)],
      # ADD_ADMIN: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_admin)],
      # MANAGE_CARDS_CHOOSE: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_manage_cards_choose)],
      # OPEN_SPEED_OR_TO_MID_NIGHT_CHOOSE: [CallbackQueryHandler(handle_open_speed_or_to_mid_night_choose)],
      # OPEN_SPEED: [MessageHandler(filters.TEXT & ~filters.COMMAND, search_target)],
      # LIST_USERS_AND_CHOOSE_ONE: [CallbackQueryHandler(list_users_and_choose_one)],
    },
    fallbacks = [
      CommandHandler("start", start), 
      MessageHandler(filters.TEXT & ~filters.COMMAND, main_menu)
    ],
  )
  application.add_handler(conv_handler)
  
  async def return_subscriptions_original_profile_func(context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(AUTHOR_ID, "جاري إغلاق البطاقات المفتوحة...")
    try:
      await asyncio.to_thread(return_subscriptions_original_profile, api)
    except Exception as e:
      await context.bot.send_message(AUTHOR_ID, f"فشل إغلاق البطاقات: {e}")
      return
    await context.bot.send_message(AUTHOR_ID, "تم إغلاق البطاقات المفتوحة بنجاح!")
  
  application.job_queue.run_repeating (
    return_subscriptions_original_profile_func,
    interval=timedelta(days=1),
    # first=timedelta(minutes=1),
    first=time_delta_to_8_am(),
  )
  # Poll the Telegram Servers
  application.run_polling()
  
# Start the main function
if __name__ == '__main__':
  main()