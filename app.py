import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from database import Database
from config import Config
import asyncio
from datetime import datetime, timedelta

# Set up logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class MiningBot:
    def __init__(self):
        self.db = Database()
        self.config = Config()
        
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        user_id = user.id
        
        # Register user if not exists
        if not self.db.get_user(user_id):
            self.db.create_user(user_id, user.username, user.first_name)
            await update.message.reply_text(
                f"🎉 Welcome {user.first_name}! to Crypto Mining Bot!\n\n"
                f"💰 You've received {self.config.STARTING_BALANCE} coins as welcome bonus!\n\n"
                "Use /mine to start mining coins!"
            )
        else:
            await update.message.reply_text(
                f"Welcome back {user.first_name}!\n\n"
                "Use /mine to mine coins!\n"
                "Use /balance to check your balance\n"
                "Use /withdraw to withdraw coins"
            )
    
    async def mine(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        user = self.db.get_user(user_id)
        
        if not user:
            await update.message.reply_text("Please use /start first!")
            return
        
        last_mine = datetime.fromisoformat(user['last_mine']) if user['last_mine'] else None
        now = datetime.now()
        
        if last_mine and (now - last_mine) < timedelta(minutes=self.config.MINE_COOLDOWN):
            remaining = (last_mine + timedelta(minutes=self.config.MINE_COOLDOWN)) - now
            minutes = int(remaining.total_seconds() // 60)
            seconds = int(remaining.total_seconds() % 60)
            
            await update.message.reply_text(
                f"⏳ Mining cooldown! Please wait {minutes}m {seconds}s before mining again."
            )
            return
        
        # Calculate mined coins
        mined_coins = self.config.calculate_mine()
        new_balance = user['balance'] + mined_coins
        
        # Update user
        self.db.update_balance(user_id, new_balance)
        self.db.update_last_mine(user_id, now.isoformat())
        
        # Add to mining history
        self.db.add_mining_history(user_id, mined_coins)
        
        await update.message.reply_text(
            f"⛏️ Mining successful!\n\n"
            f"💰 You mined: {mined_coins} coins\n"
            f"💎 Total balance: {new_balance} coins\n\n"
            f"⏰ Next mining available in {self.config.MINE_COOLDOWN} minutes"
        )
    
    async def balance(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        user = self.db.get_user(user_id)
        
        if not user:
            await update.message.reply_text("Please use /start first!")
            return
        
        mining_history = self.db.get_mining_history(user_id)
        total_mined = sum([m['amount'] for m in mining_history])
        
        await update.message.reply_text(
            f"💰 Your Balance: {user['balance']} coins\n"
            f"⛏️ Total Mined: {total_mined} coins\n"
            f"📅 Joined: {user['created_at'][:10]}\n\n"
            f"💎 Mining Rate: {self.config.MIN_MINE}-{self.config.MAX_MINE} coins per {self.config.MINE_COOLDOWN} minutes"
        )
    
    async def leaderboard(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        top_users = self.db.get_top_users(10)
        
        if not top_users:
            await update.message.reply_text("No users yet!")
            return
        
        message = "🏆 Top Miners 🏆\n\n"
        for i, user in enumerate(top_users, 1):
            message += f"{i}. {user['username'] or user['first_name']} - {user['balance']} coins\n"
        
        await update.message.reply_text(message)
    
    async def withdraw(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        user = self.db.get_user(user_id)
        
        if not user:
            await update.message.reply_text("Please use /start first!")
            return
        
        if len(context.args) < 1:
            await update.message.reply_text(
                "Usage: /withdraw <amount>\n\n"
                f"Minimum withdrawal: {self.config.MIN_WITHDRAWAL} coins\n"
                f"Your balance: {user['balance']} coins"
            )
            return
        
        try:
            amount = float(context.args[0])
        except ValueError:
            await update.message.reply_text("Please enter a valid number!")
            return
        
        if amount < self.config.MIN_WITHDRAWAL:
            await update.message.reply_text(
                f"Minimum withdrawal amount is {self.config.MIN_WITHDRAWAL} coins!"
            )
            return
        
        if amount > user['balance']:
            await update.message.reply_text("Insufficient balance!")
            return
        
        # Process withdrawal (in a real bot, this would connect to payment system)
        new_balance = user['balance'] - amount
        self.db.update_balance(user_id, new_balance)
        self.db.add_withdrawal(user_id, amount, "pending")
        
        await update.message.reply_text(
            f"✅ Withdrawal request submitted!\n\n"
            f"💰 Amount: {amount} coins\n"
            f"💎 New Balance: {new_balance} coins\n\n"
            f"Your withdrawal will be processed within 24 hours."
        )
    
    async def stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        total_users = self.db.get_total_users()
        total_coins = self.db.get_total_coins()
        total_mining = self.db.get_total_mining()
        
        await update.message.reply_text(
            f"📊 Bot Statistics\n\n"
            f"👥 Total Users: {total_users}\n"
            f"💰 Total Coins in Circulation: {total_coins}\n"
            f"⛏️ Total Coins Mined: {total_mining}\n"
            f"⚙️ Mining Cooldown: {self.config.MINE_COOLDOWN} minutes"
        )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        help_text = """
🤖 Crypto Mining Bot Commands:

/start - Start the bot and get welcome bonus
/mine - Mine coins (every 30 minutes)
/balance - Check your balance and stats
/withdraw <amount> - Withdraw coins
/leaderboard - Top miners ranking
/stats - Bot statistics
/help - Show this help message

💰 Mining: Earn 10-50 coins every 30 minutes
💎 Withdrawal: Minimum 1000 coins
        """
        await update.message.reply_text(help_text)

def main():
    bot = MiningBot()
    
    # Create application
    application = Application.builder().token(Config.BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", bot.start))
    application.add_handler(CommandHandler("mine", bot.mine))
    application.add_handler(CommandHandler("balance", bot.balance))
    application.add_handler(CommandHandler("withdraw", bot.withdraw))
    application.add_handler(CommandHandler("leaderboard", bot.leaderboard))
    application.add_handler(CommandHandler("stats", bot.stats))
    application.add_handler(CommandHandler("help", bot.help_command))
    
    # Start the bot
    if Config.WEBHOOK_URL:
        application.run_webhook(
            listen="0.0.0.0",
            port=Config.PORT,
            url_path=Config.BOT_TOKEN,
            webhook_url=f"{Config.WEBHOOK_URL}/{Config.BOT_TOKEN}"
        )
    else:
        application.run_polling()

if __name__ == '__main__':
    main()