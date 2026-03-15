import sqlite3
import os
import uuid
from datetime import datetime, timedelta

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mally.db")

try:
    with open('CurrentUser.txt', 'r') as f:
        username = f.read().strip()
    if not username:
        username = 'root'
except:
    username = 'root'

def insert_dummy_data():
    db = sqlite3.connect(DB_FILE)
    cursor = db.cursor()
    
    # Ensure user exists in db
    cursor.execute('INSERT OR IGNORE INTO user (username, password) VALUES (?, ?)', (username, 'password123'))
    
    # Add dummy entries across a few past days
    data = [
        (-4, 'I am feeling very bad and stressed.', 'Im sorry to hear that.', -0.8),
        (-4, 'This is terrible.', 'Im sorry.', -0.6),
        (-3, 'Im doing okay I guess.', 'Thats okay.', 0.0),
        (-2, 'Had a somewhat good day today. Still a bit stressful.', 'Take it easy.', 0.2),
        (-1, 'This is a fantastic application, loving it so far!', 'Thank you! Im glad you love it!', 0.8),
        (0,  'Wow, absolutely incredible output today.', 'Awesome to hear!', 0.95),
    ]
    
    for day_offset, prompt, response, mood in data:
        t = datetime.now() + timedelta(days=day_offset)
        timestamp_str = t.strftime('%Y-%m-%d %H:%M:%S')
        session_id = str(uuid.uuid4())
        cursor.execute(
            'INSERT INTO log (username, model, prompt, response, mood, session, timestamp) VALUES (?, ?, ?, ?, ?, ?, ?)',
            (username, 'gemma3:4b', prompt, response, mood, session_id, t)
        )
    
    db.commit()
    db.close()
    print("Dummy data successfully inserted for user:", username)

if __name__ == '__main__':
    insert_dummy_data()
