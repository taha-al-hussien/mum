from .db_read import *
from pathlib import Path
import sqlite3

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
  if not is_author():
    with get_conn() as conn:
      cur = conn.cursor()
      cur.execute('INSERT INTO users (tg_id, type, promisions) VALUES (?, "author", "all")', (author, ))

def add_user(truck):
  with get_conn() as conn:
    cur = conn.cursor()
    cur.execute('INSERT INTO users (name, purchase_price, notes) VALUES (?,?,?)', (truck['name'], truck['purchase_price'],  truck.get('notes', '')))
