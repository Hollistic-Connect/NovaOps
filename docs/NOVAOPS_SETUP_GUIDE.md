# 🚀 NovaOps Setup Guide

## Overview
This guide will help you set up and configure all NovaOps Phase 1 modules for the MystiConnect ecosystem.

---

## 📋 Prerequisites

1. **Python 3.8+** installed
2. **Git** for version control
3. **API Keys** (optional but recommended):
   - Supabase URL & Anon Key
   - Notion API Token
   - Plaid Client ID & Secret
   - Gmail OAuth Credentials

---

## 🔧 Installation Steps

### 1. Install Dependencies

#### Option A: Install All Dependencies
```bash
pip install -r requirements_novaops.txt
```

#### Option B: Install Core Only (No External APIs)
```bash
pip install python-dotenv
```

### 2. Create Environment Configuration

Create a `.env` file in the root directory:

```env
# Supabase Configuration
SUPABASE_URL=your_supabase_url
SUPABASE_ANON_KEY=your_supabase_anon_key

# Notion Configuration
NOTION_TOKEN=your_notion_token

# Plaid Configuration
PLAID_CLIENT_ID=your_plaid_client_id
PLAID_SECRET=your_plaid_secret
PLAID_ENV=development  # or production

# Gmail Configuration
GMAIL_FROM_EMAIL=noreply@mysticonnect.ai

# OpenAI Configuration (for future AI features)
OPENAI_API_KEY=your_openai_api_key
```

### 3. Initialize Data Directories

The modules will automatically create these directories on first run:
- `data/tasks/`
- `data/finance/`
- `data/diagnostics/`
- `data/legal/`
- `data/communications/`
- `data/strategy/`
- `data/credentials/`

---

## 🏃 Running the Modules

### Test All Modules
```bash
python test_novaops_modules.py
```

### Individual Module Tests
```bash
# Task Manager
python task_manager.py

# Finance Controller
python core/finance_controller.py

# Diagnostics Engine
python core/diagnostics_engine.py

# Legal Tracker
python core/legal_tracker.py

# Communications Assistant
python core/comms_assistant.py

# Gmail API
python integrations/gmail_api.py

# Strategy Reminder
python core/strategy_reminder.py
```

---

## 🔌 API Integration Setup

### Supabase Setup
1. Create a project at [supabase.com](https://supabase.com)
2. Create the following tables:
   ```sql
   -- Tasks table
   CREATE TABLE tasks (
     id TEXT PRIMARY KEY,
     title TEXT NOT NULL,
     description TEXT,
     status TEXT,
     priority TEXT,
     created_at TIMESTAMP,
     updated_at TIMESTAMP,
     due_date TIMESTAMP,
     assigned_to TEXT,
     tags TEXT[],
     project_id TEXT,
     parent_task_id TEXT,
     subtasks TEXT[],
     metadata JSONB
   );

   -- Financial transactions table
   CREATE TABLE financial_transactions (
     id TEXT PRIMARY KEY,
     account_id TEXT NOT NULL,
     amount DECIMAL(15,2),
     type TEXT,
     category TEXT,
     description TEXT,
     date TIMESTAMP,
     created_at TIMESTAMP,
     metadata JSONB
   );

   -- Compliance requirements table
   CREATE TABLE compliance_requirements (
     id TEXT PRIMARY KEY,
     entity_id TEXT NOT NULL,
     type TEXT,
     name TEXT,
     description TEXT,
     due_date TIMESTAMP,
     status TEXT,
     metadata JSONB
   );
   ```

### Gmail OAuth Setup
1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project or select existing
3. Enable Gmail API
4. Create OAuth 2.0 credentials
5. Download credentials as JSON
6. Save to `data/credentials/gmail_credentials.json`
7. Run the Gmail module to authenticate:
   ```bash
   python integrations/gmail_api.py
   ```

### Plaid Setup
1. Sign up at [plaid.com](https://plaid.com)
2. Get your Client ID and Secret
3. Add to `.env` file
4. Start with development environment

### Notion Setup
1. Create an integration at [notion.so/my-integrations](https://notion.so/my-integrations)
2. Copy the Internal Integration Token
3. Share your Notion database with the integration
4. Add token to `.env` file

---

## 📊 Module Features

### Task Manager
- ✅ Create, update, delete tasks
- ✅ Subtask support
- ✅ Priority and status tracking
- ✅ Supabase/Notion sync
- ✅ Overdue detection
- ✅ Task statistics

### Finance Controller
- ✅ Account management
- ✅ Transaction tracking
- ✅ Cash flow analysis
- ✅ Plaid bank sync
- ✅ Financial reporting
- ✅ CSV export

### Diagnostics Engine
- ✅ System health monitoring
- ✅ Performance metrics
- ✅ ANONOVA event tracking
- ✅ Alert generation
- ✅ Trend analysis
- ✅ Recommendations

### Legal Tracker
- ✅ Entity management
- ✅ Compliance tracking
- ✅ Deadline alerts
- ✅ Document attachments
- ✅ Compliance reports

### Communications Assistant
- ✅ MystiDNA tone transformation
- ✅ Email template management
- ✅ Scheduled sending
- ✅ Tone analysis
- ✅ Sacred phrase library

### Gmail API
- ✅ OAuth authentication
- ✅ Email sending
- ✅ Bulk email support
- ✅ Draft creation
- ✅ Mock mode for testing

### Strategy Reminder
- ✅ Strategic goal tracking
- ✅ Monthly reflections
- ✅ Drift detection
- ✅ Sacred alignment
- ✅ Action item generation

---

## 🐛 Troubleshooting

### Module won't start
- Check Python version: `python --version` (needs 3.8+)
- Verify dependencies: `pip list`
- Check `.env` file exists and has correct values

### API connection errors
- Verify API credentials in `.env`
- Check internet connection
- Ensure API services are active

### Missing dependencies
- Run without external APIs (modules have mock modes)
- Install only needed dependencies
- Check `requirements_novaops.txt` for versions

### Data not persisting
- Check `data/` directory permissions
- Ensure sufficient disk space
- Verify JSON files are not corrupted

---

## 🔒 Security Notes

1. **Never commit `.env` file** to version control
2. **Keep API keys secure** - use environment variables
3. **Rotate credentials** regularly
4. **Use test mode** for development
5. **Backup data** directories regularly

---

## 🚀 Next Steps

1. **Configure external APIs** for full functionality
2. **Set up automated backups** for data directories
3. **Create scheduled tasks** for:
   - Daily diagnostics reports
   - Weekly compliance checks
   - Monthly strategy reflections
4. **Integrate with Discord bot** for notifications
5. **Build dashboard** for unified view

---

## 📞 Support

For issues or questions:
- Check module logs in respective directories
- Review test results: `test_results_novaops.json`
- Consult individual module documentation
- Contact the MystiConnect development team

---

*"Sacred code, sacred mission. NovaOps empowers the digital divine."* ✨ 