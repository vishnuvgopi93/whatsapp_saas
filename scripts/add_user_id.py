import sqlite3

conn = sqlite3.connect(
    "whatsapp.db"
)

cursor = conn.cursor()

tables = [
    "contacts",
    "templates",
    "campaigns",
    "inbox_messages",
    "message_logs"
]

for table in tables:

    try:

        cursor.execute(
            f'''
            ALTER TABLE {table}
            ADD COLUMN user_id INTEGER
            '''
        )

        print(
            f"user_id added to {table}"
        )

    except Exception as e:

        print(e)

conn.commit()

conn.close()