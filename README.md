# SRA Bot — የሥራ አቅም አስተዳደር ቦት

A Telegram bot for managing worker availability in Amharic.

---

## Features
- Worker self-registration (name, age, location, phone, profile photo)
- Admin approval gate — no worker is active until you approve them
- Workers set their status: 🟢 ነፃ ነኝ (Available) or 🔴 ተሰማርቻለሁ (Occupied)
- Admin commands to list all workers and their live statuses
- Instant notifications to both admin and worker on approve/reject

---

## Setup Instructions

### 1. Create a Telegram Bot
1. Open Telegram, search for **@BotFather**
2. Send `/newbot` and follow the steps
3. Copy the **API Token** you receive

### 2. Get Your Telegram Admin ID
1. Search for **@userinfobot** on Telegram
2. Send `/start` — it will reply with your numeric ID (e.g. `123456789`)

### 3. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure the Bot
Open `config.py` and replace the placeholders:

```python
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"     # from BotFather
ADMIN_ID  = 123456789                 # your numeric Telegram ID
```

Or set environment variables (recommended):
```bash
export BOT_TOKEN="your_token_here"
export ADMIN_ID="123456789"
```

### 5. Run the Bot
```bash
python bot.py
```

---

## Admin Commands

| Command | Description |
|---------|-------------|
| `/admin` | Show dashboard (totals, available, occupied, pending) |
| `/workers` | List all approved workers with current status |
| `/pending` | Review and approve/reject pending registrations |

---

## Worker Flow
1. Worker sends `/start` → fills registration form (name, age, location, phone, photo)
2. Admin receives notification with photo and Approve / Reject buttons
3. On approval → worker gets notified and can now set their status
4. Worker taps **🟢 ነፃ ነኝ** or **🔴 ተሰማርቻለሁ** anytime
5. Admin sees live statuses via `/workers`

---

## File Structure
```
sra_bot/
├── bot.py              # Entry point
├── config.py           # Token & Admin ID
├── database.py         # SQLite database layer
├── requirements.txt
├── handlers/
│   ├── __init__.py
│   ├── registration.py # Multi-step registration conversation
│   ├── status.py       # Available / Occupied buttons
│   └── admin.py        # Admin panel & approval callbacks
└── sra.db              # Auto-created on first run
```

---

## Running as a Service (Linux/VPS)

Create `/etc/systemd/system/sra_bot.service`:

```ini
[Unit]
Description=SRA Telegram Bot
After=network.target

[Service]
User=your_user
WorkingDirectory=/path/to/sra_bot
Environment=BOT_TOKEN=your_token_here
Environment=ADMIN_ID=123456789
ExecStart=/usr/bin/python3 bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl enable sra_bot
sudo systemctl start sra_bot
```
