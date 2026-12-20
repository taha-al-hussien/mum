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

def get_users_table():
  conn = get_conn()
  rows = conn.execute('SELECT * FROM users').fetchall()
  conn.close()
  return rows

def is_author():
  conn = get_conn()
  row = conn.execute('SELECT * FROM users WHERE type = "author"').fetchone()
  conn.close()
  return bool(row)
  

def get_subscriptions_table():
  conn = get_conn()
  rows = conn.execute('SELECT * FROM subscriptions').fetchall()
  conn.close()
  return rows
  
def get_midnight_speed_record_table():
  conn = get_conn()
  rows = conn.execute('SELECT * FROM midnight_speed_record').fetchall()
  conn.close()
  return rows
  
def get_users_log_table():
  conn = get_conn()
  rows = conn.execute('SELECT * FROM users_log').fetchall()
  conn.close()
  return rows
  