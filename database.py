import sqlite3
import os
from datetime import datetime
import psycopg2
from urllib.parse import urlparse
from config import Config

class Database:
    def __init__(self):
        self.db_url = Config.DATABASE_URL
        self.init_database()
    
    def get_connection(self):
        if self.db_url.startswith('postgres://') or self.db_url.startswith('postgresql://'):
            # PostgreSQL (for Render)
            result = urlparse(self.db_url)
            conn = psycopg2.connect(
                database=result.path[1:],
                user=result.username,
                password=result.password,
                host=result.hostname,
                port=result.port
            )
        else:
            # SQLite (for local development)
            conn = sqlite3.connect('mining_bot.db')
        return conn
    
    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.db_url.startswith('postgres'):
            # PostgreSQL tables
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id BIGINT PRIMARY KEY,
                    username VARCHAR(255),
                    first_name VARCHAR(255),
                    balance DECIMAL DEFAULT 0,
                    last_mine TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS mining_history (
                    id SERIAL PRIMARY KEY,
                    user_id BIGINT,
                    amount DECIMAL,
                    mined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS withdrawals (
                    id SERIAL PRIMARY KEY,
                    user_id BIGINT,
                    amount DECIMAL,
                    status VARCHAR(50) DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')
        else:
            # SQLite tables
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    balance REAL DEFAULT 0,
                    last_mine TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS mining_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    amount REAL,
                    mined_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS withdrawals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    amount REAL,
                    status TEXT DEFAULT 'pending',
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')
        
        conn.commit()
        conn.close()
    
    def create_user(self, user_id, username, first_name):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.db_url.startswith('postgres'):
            cursor.execute(
                'INSERT INTO users (user_id, username, first_name, balance) VALUES (%s, %s, %s, %s) ON CONFLICT (user_id) DO NOTHING',
                (user_id, username, first_name, Config.STARTING_BALANCE)
            )
        else:
            cursor.execute(
                'INSERT OR IGNORE INTO users (user_id, username, first_name, balance) VALUES (?, ?, ?, ?)',
                (user_id, username, first_name, Config.STARTING_BALANCE)
            )
        
        conn.commit()
        conn.close()
    
    def get_user(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.db_url.startswith('postgres'):
            cursor.execute('SELECT * FROM users WHERE user_id = %s', (user_id,))
        else:
            cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        
        user = cursor.fetchone()
        conn.close()
        
        if user:
            if self.db_url.startswith('postgres'):
                return {
                    'user_id': user[0],
                    'username': user[1],
                    'first_name': user[2],
                    'balance': float(user[3]),
                    'last_mine': user[4],
                    'created_at': user[5]
                }
            else:
                return {
                    'user_id': user[0],
                    'username': user[1],
                    'first_name': user[2],
                    'balance': user[3],
                    'last_mine': user[4],
                    'created_at': user[5]
                }
        return None
    
    def update_balance(self, user_id, balance):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.db_url.startswith('postgres'):
            cursor.execute('UPDATE users SET balance = %s WHERE user_id = %s', (balance, user_id))
        else:
            cursor.execute('UPDATE users SET balance = ? WHERE user_id = ?', (balance, user_id))
        
        conn.commit()
        conn.close()
    
    def update_last_mine(self, user_id, last_mine):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.db_url.startswith('postgres'):
            cursor.execute('UPDATE users SET last_mine = %s WHERE user_id = %s', (last_mine, user_id))
        else:
            cursor.execute('UPDATE users SET last_mine = ? WHERE user_id = ?', (last_mine, user_id))
        
        conn.commit()
        conn.close()
    
    def add_mining_history(self, user_id, amount):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.db_url.startswith('postgres'):
            cursor.execute('INSERT INTO mining_history (user_id, amount) VALUES (%s, %s)', (user_id, amount))
        else:
            cursor.execute('INSERT INTO mining_history (user_id, amount) VALUES (?, ?)', (user_id, amount))
        
        conn.commit()
        conn.close()
    
    def get_mining_history(self, user_id, limit=50):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.db_url.startswith('postgres'):
            cursor.execute('SELECT * FROM mining_history WHERE user_id = %s ORDER BY mined_at DESC LIMIT %s', (user_id, limit))
        else:
            cursor.execute('SELECT * FROM mining_history WHERE user_id = ? ORDER BY mined_at DESC LIMIT ?', (user_id, limit))
        
        history = cursor.fetchall()
        conn.close()
        
        result = []
        for item in history:
            if self.db_url.startswith('postgres'):
                result.append({
                    'id': item[0],
                    'user_id': item[1],
                    'amount': float(item[2]),
                    'mined_at': item[3]
                })
            else:
                result.append({
                    'id': item[0],
                    'user_id': item[1],
                    'amount': item[2],
                    'mined_at': item[3]
                })
        return result
    
    def get_top_users(self, limit=10):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.db_url.startswith('postgres'):
            cursor.execute('SELECT * FROM users ORDER BY balance DESC LIMIT %s', (limit,))
        else:
            cursor.execute('SELECT * FROM users ORDER BY balance DESC LIMIT ?', (limit,))
        
        users = cursor.fetchall()
        conn.close()
        
        result = []
        for user in users:
            if self.db_url.startswith('postgres'):
                result.append({
                    'user_id': user[0],
                    'username': user[1],
                    'first_name': user[2],
                    'balance': float(user[3]),
                    'last_mine': user[4],
                    'created_at': user[5]
                })
            else:
                result.append({
                    'user_id': user[0],
                    'username': user[1],
                    'first_name': user[2],
                    'balance': user[3],
                    'last_mine': user[4],
                    'created_at': user[5]
                })
        return result
    
    def add_withdrawal(self, user_id, amount, status='pending'):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.db_url.startswith('postgres'):
            cursor.execute('INSERT INTO withdrawals (user_id, amount, status) VALUES (%s, %s, %s)', (user_id, amount, status))
        else:
            cursor.execute('INSERT INTO withdrawals (user_id, amount, status) VALUES (?, ?, ?)', (user_id, amount, status))
        
        conn.commit()
        conn.close()
    
    def get_total_users(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM users')
        count = cursor.fetchone()[0]
        conn.close()
        
        return count
    
    def get_total_coins(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.db_url.startswith('postgres'):
            cursor.execute('SELECT SUM(balance) FROM users')
        else:
            cursor.execute('SELECT SUM(balance) FROM users')
        
        total = cursor.fetchone()[0] or 0
        conn.close()
        
        return float(total)
    
    def get_total_mining(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.db_url.startswith('postgres'):
            cursor.execute('SELECT SUM(amount) FROM mining_history')
        else:
            cursor.execute('SELECT SUM(amount) FROM mining_history')
        
        total = cursor.fetchone()[0] or 0
        conn.close()
        
        return float(total)