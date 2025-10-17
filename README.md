# Telegram Mining Bot

A cryptocurrency mining simulation bot for Telegram that allows users to mine virtual coins.

## Features

- 🎯 Mine coins every 30 minutes
- 💰 Balance tracking and statistics
- 🏆 Leaderboard system
- 💸 Withdrawal system
- 📊 Bot statistics
- 💾 PostgreSQL/SQLite database support

## Setup Instructions

### 1. Create a Telegram Bot
- Message @BotFather on Telegram
- Use `/newbot` command
- Follow instructions to get your BOT_TOKEN

### 2. Deploy to Render

#### Method 1: Using Render Dashboard
1. Fork this repository
2. Go to [Render Dashboard](https://dashboard.render.com)
3. Click "New +" → "Web Service"
4. Connect your GitHub repository
5. Use these settings:
   - **Name**: `telegram-mining-bot`
   - **Environment**: `Python`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`

#### Method 2: Using Render CLI
1. Install Render CLI
2. Run: `render deploy`

### 3. Environment Variables
Set these environment variables in Render:

- `BOT_TOKEN`: Your Telegram bot token from BotFather
- `DATABASE_URL`: Automatically provided by Render PostgreSQL
- `WEBHOOK_URL`: Automatically set by Render

### 4. Database
The bot automatically uses:
- PostgreSQL on Render (production)
- SQLite locally (development)

## Bot Commands

- `/start` - Start the bot and get welcome bonus
- `/mine` - Mine coins (every 30 minutes)
- `/balance` - Check your balance
- `/withdraw <amount>` - Withdraw coins
- `/leaderboard` - Top miners ranking
- `/stats` - Bot statistics
- `/help` - Show help message

## Local Development

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and set your variables
4. Run: `python app.py`

## Configuration

Edit `config.py` to customize:
- Mining rates and cooldown
- Starting balance
- Withdrawal limits

## License

MIT License