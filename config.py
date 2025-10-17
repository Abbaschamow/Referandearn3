import os
import random
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Bot Configuration
    BOT_TOKEN = os.getenv('BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE')
    
    # Webhook settings for Render
    WEBHOOK_URL = os.getenv('WEBHOOK_URL', '')
    PORT = int(os.getenv('PORT', 8443))
    
    # Mining Configuration
    MIN_MINE = 10
    MAX_MINE = 50
    MINE_COOLDOWN = 30  # minutes
    
    # Economy Configuration
    STARTING_BALANCE = 100
    MIN_WITHDRAWAL = 1000
    
    # Database Configuration
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///mining_bot.db')
    
    @staticmethod
    def calculate_mine():
        return random.randint(Config.MIN_MINE, Config.MAX_MINE)