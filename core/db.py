import sqlite3
from core.config import DB_PATH

# ---------------- DATABASE INIT ---------------- #

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS passwords (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            website TEXT NOT NULL,
            username TEXT NOT NULL,
            password_enc TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

# ---------------- HELPERS ---------------- #

def encrypt(cipher, plain_text):
    return cipher.encrypt(plain_text.encode()).decode()

def decrypt(cipher, enc_text):
    return cipher.decrypt(enc_text.encode()).decode()

# ---------------- CRUD OPERATIONS ---------------- #

def add_entry(cipher, website, username, password):
    enc = encrypt(cipher, password)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("INSERT INTO passwords (website, username, password_enc) VALUES (?, ?, ?)",
                (website, username, enc))

    conn.commit()
    conn.close()


def list_entries(cipher):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT id, website, username, password_enc FROM passwords")
    rows = cur.fetchall()
    conn.close()

    result = []
    for rid, website, username, enc in rows:
        try:
            pw = decrypt(cipher, enc)
        except Exception:
            pw = "<DECRYPTION FAILED>"
        result.append({
            "id": rid,
            "website": website,
            "username": username,
            "password": pw
        })
    return result


def get_entry_by_id(cipher, entry_id):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT id, website, username, password_enc FROM passwords WHERE id = ?", (entry_id,))
    row = cur.fetchone()
    conn.close()

    if not row:
        return None
    
    rid, website, username, enc = row
    return {
        "id": rid,
        "website": website,
        "username": username,
        "password": decrypt(cipher, enc)
    }


def update_entry(cipher, entry_id, website, username, password):
    enc = encrypt(cipher, password)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        UPDATE passwords
        SET website = ?, username = ?, password_enc = ?
        WHERE id = ?
    """, (website, username, enc, entry_id))

    conn.commit()
    conn.close()


def delete_entry(entry_id):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("DELETE FROM passwords WHERE id = ?", (entry_id,))

    conn.commit()
    conn.close()
