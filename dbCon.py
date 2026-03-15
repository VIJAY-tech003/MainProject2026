import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "mally.db")

def init_db():
    try:
        db = sqlite3.connect(DB_FILE)
        cursor = db.cursor()
        
        # Create user table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS user (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL
        )
        ''')
        
        # Create log table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            model TEXT,
            prompt TEXT,
            response TEXT,
            mood REAL,
            session TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # Create history view
        cursor.execute('''
        CREATE VIEW IF NOT EXISTS history AS
        SELECT session, username, GROUP_CONCAT(event, '') AS event
        FROM (
            SELECT '[b]You:[/b] ' || prompt || ':\n\n[b]MallyBot:[/b] ' || response || ':\n\n' AS event,
                   session, username
            FROM log
            ORDER BY timestamp
        ) AS chat
        GROUP BY session, username
        ''')
        
        # Create sentiment view
        cursor.execute('''
        CREATE VIEW IF NOT EXISTS sentiment AS
        SELECT date(timestamp) AS date, AVG(mood) AS mood, username
        FROM log
        GROUP BY date(timestamp), username
        ORDER BY date
        ''')
        
        db.commit()
    except Exception as e:
        print('DB Init Error:', e)
    finally:
        if db:
            db.close()

# Initialize DB on import
init_db()

def get_db():
    return sqlite3.connect(DB_FILE)

def chatHistory(username):
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute('select session, event from history where username = ?', (username,))
        data = cursor.fetchall()
    except Exception as e:
        print('Connection failed: ', e)
        data = []
    finally:
        if db:
            db.close()
    return data

def getUser(user):
    data = None
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute('select * from user where username=?', (user,))
        data = cursor.fetchone()
    except Exception as e:
        print('Connection failed: ', e)
    finally:
        if db:
            db.close()
    if data is None:
        return {None: None}
    return {data[0]: data[1]}

def regUser(username, password):
    data = None
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute('select * from user where username=?', (username,))
        data = cursor.fetchone()
        if data is None:
            cursor.execute('insert into user (username, password) values (?, ?)', (username, password))
            db.commit()
            print('Registration Successful.')
    except Exception as e:
        print('Connection failed: ', e)
    finally:
        if db:
            db.close()
    if data is not None:
        return False
    return True

def chatHistoryLog(username, model, prompt, response, mood, session):
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute('insert into log (username, model, prompt, response, mood, session) values (?, ?, ?, ?, ?, ?)', (username, model, prompt, response, mood, session))
        db.commit()
    except Exception as e:
        print('Connection failed: ', e)
    finally:
        if db:
            db.close()

def getSentimentalReport(user):
    f_data = []
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute('select date, mood from sentiment where username = ?', (user,))
        data = cursor.fetchall()
        if data is None:
            return None
        for date, deci in data:
            f_data.append([str(date), str(deci)])
    except Exception as e:
        print('Connection failed: ', e)
    finally:
        if db:
            db.close()
    return f_data
