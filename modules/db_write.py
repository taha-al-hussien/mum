from .db_read import *
from pathlib import Path
import sqlite3
from datetime import datetime

DB_FOLDER_PATH = Path(__file__).resolve().parent.parent / 'database'
DB_FOLDER_PATH.mkdir(parents=True, exist_ok=True)
DB_PATH = DB_FOLDER_PATH / 'bot.db'
SCHEMA_PATH = DB_FOLDER_PATH / 'schema.sql'

def get_conn():
  conn = sqlite3.connect(DB_PATH)
  conn.execute("PRAGMA foreign_keys = ON")
  conn.row_factory = sqlite3.Row
  return conn

def init_db():
  conn = get_conn()
  schema = SCHEMA_PATH.read_text(encoding="utf-8")
  conn.executescript(schema)
  conn.commit()
  conn.close()

def init_author(author):
  if not is_author_exists():
    with get_conn() as conn:
      cur = conn.cursor()
      cur.execute('INSERT INTO users (tg_id, type) VALUES (?, "author")', (author, ))

def add_user(user):
  try:
    with get_conn() as conn:
      cur = conn.cursor()
      cur.execute('INSERT INTO users (tg_id, type) VALUES (?,?)', (user["tg_id"], user["type"]))
  except sqlite3.IntegrityError:
    raise ValueError("The user alredy exists.")

def add_user_subscription(subscription):
  try:
    with get_conn() as conn:
      cur = conn.cursor()
      cur.execute('INSERT INTO subscriptions (user_id, type, username) VALUES (?,?,?)', (subscription["user_id"], subscription["type"], subscription["username"]))
  except sqlite3.IntegrityError:
    raise ValueError("The user alredy exists.")

def subscription_speed_opened(original_profile, subscription_id=None, temp_user=None):
  if subscription_id:
    try:
      with get_conn() as conn:
        cur = conn.cursor()
        cur.execute('INSERT INTO midnight_speed_record (subscription_id, opened_at, original_profile) VALUES (?,?,?)', (subscription_id, datetime.now(), original_profile))
    except sqlite3.IntegrityError:
      raise ValueError("The user alredy exists.")
  else:
    try:
      with get_conn() as conn:
        cur = conn.cursor()
        cur.execute('INSERT INTO midnight_speed_record (opened_at, original_profile, temp_user) VALUES (?,?,?)', (datetime.now(), original_profile, temp_user))
    except sqlite3.IntegrityError:
      raise ValueError("The user alredy exists.")

def subscription_speed_closed(id):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM midnight_speed_record WHERE id = ?', (id,))


def delete_user(tg_id):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('DELETE FROM users WHERE tg_id = ?', (tg_id, ))

def log_last_use(user_id, date_used):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('UPDATE users SET last_use = ? WHERE id = ?', (user_id, date_used))
