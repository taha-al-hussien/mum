from pathlib import Path
import sqlite3

DB_FOLDER_PATH = Path(__file__).resolve().parent.parent / 'database'
DB_FOLDER_PATH.mkdir(parents=True, exist_ok=True)
DB_PATH = DB_FOLDER_PATH / 'bot.db'

def get_conn():
  conn = sqlite3.connect(DB_PATH)
  conn.execute("PRAGMA foreign_keys = ON")
  conn.row_factory = sqlite3.Row
  return conn

def get_users_table(d={}):
  conn = get_conn()
  if d.__len__() > 1:
    raise ValueError("Dict length must be equals to 1.")
  rows = []
  if d:
    rows = conn.execute(f'SELECT * FROM users WHERE {list(d.keys())[0] if list(d.keys())[0] in [row[1] for row in conn.execute("PRAGMA table_info(users)").fetchall()] else None} = ?',(list(d.values())[0], )).fetchall()
  else:
    rows = conn.execute('SELECT * FROM users').fetchall()
  conn.close()
  return rows

def is_author_exists():
  conn = get_conn()
  row = conn.execute('SELECT * FROM users WHERE type = "author"').fetchone()
  conn.close()
  return bool(row)
  
def get_user_by_id(id):
  conn = get_conn()
  user = conn.execute('SELECT * FROM users WHERE tg_id = ?', (id, )).fetchone()
  conn.close()
  return user

def get_subscriptions_table():
  conn = get_conn()
  rows = conn.execute('SELECT * FROM subscriptions').fetchall()
  conn.close()
  return rows
  
def get_user_subscriptions_by_user_id(user_id):
  conn = get_conn()
  rows = conn.execute('SELECT * FROM subscriptions WHERE user_id = ?',(user_id, )).fetchall()
  conn.close()
  return rows
  
def get_user_subscriptions_by_id(id):
  conn = get_conn()
  row = conn.execute('SELECT * FROM subscriptions WHERE id = ?',(id, )).fetchone()
  conn.close()
  return row
  
def get_tg_id_by_user_subscription(type, username):
  conn = get_conn()
  rows = conn.execute('SELECT user_id FROM subscriptions WHERE type = ? AND username = ? ',(type, username)).fetchone()
  conn.close()
  return rows
  
def user_has_subscriptions(id):
  conn = get_conn()
  user = conn.execute('SELECT * FROM subscriptions WHERE user_id = ?', (id, )).fetchone()
  conn.close()
  return bool(user)

def get_midnight_speed_record_table():
  conn = get_conn()
  rows = conn.execute('SELECT * FROM midnight_speed_record').fetchall()
  conn.close()
  return rows
  
def is_subscription_speed_opened(subscription_id):
  conn = get_conn()
  user = conn.execute('SELECT * FROM midnight_speed_record WHERE subscription_id = ?', (subscription_id, )).fetchone()
  conn.close()
  return bool(user)
  
def get_users_log_table():
  conn = get_conn()
  rows = conn.execute('SELECT * FROM users_log').fetchall()
  conn.close()
  return rows
  