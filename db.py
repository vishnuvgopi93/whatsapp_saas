import sqlite3

DB_NAME = "whatsapp.db"

# ====================================
# DATABASE CONNECTION
# ====================================

def get_connection():

    conn = sqlite3.connect(
        DB_NAME
    )

    conn.row_factory = sqlite3.Row

    return conn

# ====================================
# INITIALIZE DATABASE
# ====================================

def init_db():

    conn = get_connection()

    cursor = conn.cursor()

    # ====================================
    # CONTACTS
    # ====================================

    cursor.execute("""

    CREATE TABLE IF NOT EXISTS contacts (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        name TEXT,

        phone TEXT,

        consent_status TEXT DEFAULT 'unknown',

        source TEXT DEFAULT 'manual',

        consent_updated_at TEXT,

        last_reply_time TEXT,

        user_id INTEGER
    )

    """)

    # ====================================
    # TEMPLATES
    # ====================================
    cursor.execute("""

    CREATE TABLE IF NOT EXISTS templates (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        name TEXT,

        category TEXT,

        header_type TEXT,

        header_content TEXT,

        body_text TEXT,

        status TEXT DEFAULT 'draft',
        
        variables TEXT,

        user_id INTEGER
    )

    """)

    # ====================================
    # MESSAGE LOGS
    # ====================================

    cursor.execute("""

    CREATE TABLE IF NOT EXISTS message_logs (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        campaign_id INTEGER,

        phone TEXT,

        template_name TEXT,

        status TEXT,

        reply_status TEXT DEFAULT 'no_reply',

        user_id INTEGER,

        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )

    """)

    # ====================================
    # CAMPAIGNS
    # ====================================
    cursor.execute("""

        CREATE TABLE IF NOT EXISTS campaigns (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        name TEXT,

        template_name TEXT,

        category TEXT,

        total_sent INTEGER,

        status TEXT DEFAULT 'completed',

        user_id INTEGER,

        created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """)
    
    # ====================================
    # INBOX MESSAGES
    # ====================================

    cursor.execute("""

        CREATE TABLE IF NOT EXISTS inbox_messages (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        sender_phone TEXT,

        message_text TEXT,

        is_read INTEGER DEFAULT 0,

        created_at TEXT DEFAULT CURRENT_TIMESTAMP,

         user_id INTEGER
    )
    """)    
    # ====================================
    # USERS
    # ====================================

    cursor.execute("""

    CREATE TABLE IF NOT EXISTS users (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        name TEXT,

        email TEXT UNIQUE,

        password TEXT
    )

    """)

    conn.commit()

    conn.close()