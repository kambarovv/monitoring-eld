# ELD Bot + Admin Panel

Telegram HOS monitoring bot for Factor ELD with web admin panel.

## Features
- ✅ Monitors drivers every 1 minute
- ✅ Alerts at 30 min remaining (Drive / Break / Shift / Cycle)
- ✅ Alerts at 0 min — repeats every 30 min until fixed
- ✅ "Mark as fixed" button shows which worker fixed it
- ✅ Tags on-duty workers based on timetable
- ✅ Clickable driver name → opens logbook
- ✅ Web admin panel (companies, workers, schedule, settings)
- ✅ Multi-ELD provider ready (Factor + future Samsara/Motive)

---

## Deploy to Railway

### 1. Push to GitHub
```bash
git init
git add .
git commit -m "Initial ELD bot"
git remote add origin https://github.com/YOUR_USERNAME/eld-bot.git
git push -u origin main
```

### 2. Create Railway project
1. Go to https://railway.app
2. New Project → Deploy from GitHub repo
3. Select your repo

### 3. Set environment variables in Railway
Go to Variables tab and add:

```
BOT_TOKEN=8972722379:AAGb6mnyAIXvu3JxLshUAf9sIeTa3-r0fAA
GROUP_ID=-5170101243
ELD_BASE_URL=https://api.drivehos.app/partner
PROVIDER_KEY=96629a2842e6d7ada54a17f55fceefaf522327e90a86691c2f659602c621a292
SECRET_KEY=your-random-secret-key-here
ADMIN_USERNAME=admin
ADMIN_PASSWORD=your-strong-password
DATABASE_URL=sqlite+aiosqlite:///./eld_bot.db
```

### 4. Deploy
Railway will auto-deploy. Your panel will be at:
`https://your-project.up.railway.app`

---

## First setup in Web Panel

1. Open the web panel URL
2. Login: admin / (your password)
3. **Companies** → Add your 5 companies with their company keys
4. **Workers** → Add all 10 workers with their Telegram usernames
5. **Schedule** → Set up the timetable (Day/Main/Night shifts)
6. **Settings** → Verify thresholds (30 min warn, 30 min repeat)

---

## Important: Telegram Group Setup

1. Add your bot to the group
2. Make the bot an **admin** in the group
3. The GROUP_ID should be negative (e.g. -5170101243)
   - If unsure, forward a message from the group to @userinfobot

---

## Adding more companies later

Go to Web Panel → Companies → Add Company
- Paste the Company Key from Factor ELD
- Toggle Active to enable monitoring

## Adding more ELD providers later

The `eld_client.py` uses a provider pattern.
Future providers (Samsara, Motive) can be added as new classes
and selected per-company via the "ELD Provider" dropdown in the panel.

---

## Project structure
```
eld-bot/
├── bot/
│   ├── main.py          # Bot entry point + scheduler
│   ├── config.py        # Config / env vars
│   ├── database.py      # SQLAlchemy models
│   ├── eld_client.py    # Factor ELD API client
│   ├── monitor.py       # HOS check logic
│   └── handlers.py      # Telegram callbacks (Mark as fixed)
├── web_api/
│   └── main.py          # FastAPI REST API
├── web/
│   └── src/App.jsx      # React admin panel
├── Dockerfile
├── railway.toml
├── requirements.txt
└── .env.example
```
