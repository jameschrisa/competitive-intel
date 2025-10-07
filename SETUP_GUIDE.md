# 🚀 Setup Guide - Market Intelligence Automation

**Quick start guide to get your competitor tracking system running in 15 minutes**

## 📋 Pre-Setup Checklist

Before you begin, ensure you have:

- [ ] Python 3.8+ installed (`python --version`)
- [ ] A Notion account
- [ ] An OpenAI account with API access
- [ ] List of competitor websites you want to track

## 🛠 Step-by-Step Setup

### Step 1: Project Setup (2 minutes)

```bash
# Clone the project
cd /path/to/your/projects
git clone <repository-url> MarketIntel
cd MarketIntel

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env
```

### Step 2: Get OpenAI API Key (3 minutes)

1. Go to https://platform.openai.com/api-keys
2. Click **"+ Create new secret key"**
3. Name it "Market Intelligence"
4. Copy the key (starts with `sk-`)
5. Add to `.env`:
   ```
   OPENAI_API_KEY=sk-your-key-here
   ```

**💡 Tip**: You'll need credits in your OpenAI account. Each competitor analysis costs ~$0.05-0.10.

### Step 3: Setup Notion Integration (5 minutes)

#### 3a. Create Notion Database

1. Open Notion
2. Create a new page called "Market Intelligence"
3. Add a database with these **exact columns**:

| Column Name | Type |
|-------------|------|
| Competitor | Title |
| Date | Date |
| Changes Detected | Checkbox |
| Changed Elements | Multi-select |
| Source URL | URL |

#### 3b. Create Integration

1. Go to https://www.notion.so/my-integrations
2. Click **"+ New integration"**
3. Fill in:
   - Name: `Market Intelligence`
   - Logo: (optional)
   - Associated workspace: Select your workspace
4. Click **"Submit"**
5. Copy the **"Internal Integration Token"** (starts with `secret_`)

#### 3c. Connect Integration to Database

1. Go back to your Market Intelligence page in Notion
2. Click the **"•••"** button (top right of the database)
3. Select **"+ Add connections"**
4. Search for "Market Intelligence" and select it
5. Click **"Confirm"**

#### 3d. Get Database ID

1. Open your database in Notion
2. Copy the URL from your browser
3. Extract the database ID from the URL:
   ```
   https://notion.so/workspace/DATABASE_ID?v=view_id
                            ^^^^^^^^^^^
                            This part is your database ID
   ```

#### 3e. Add to Environment

Add to your `.env` file:
```
NOTION_TOKEN=secret_your-integration-token-here
NOTION_DATABASE_ID=your-database-id-here
```

### Step 4: Configure Competitors (3 minutes)

Edit `config.yaml` and replace the example competitors with your real ones:

```yaml
competitors:
  - name: "Acme Corp"
    url: "https://acme.com"
    selectors:
      hero_headline: "h1"
      main_benefits: ".benefits, .value-props"
      pricing: ".pricing"

  - name: "Beta Industries"
    url: "https://beta.com"
    selectors:
      hero_headline: "h1, .hero-title"
      main_benefits: ".features"
      pricing: ".price"
```

**🔍 Finding CSS Selectors**:
1. Go to competitor website
2. Right-click on headline → "Inspect Element"
3. Look for element tag (like `<h1>` or `<div class="hero-title">`)
4. Use `h1` or `.hero-title` as selector
5. Test in browser console: `document.querySelector("h1")`

### Step 5: Test Everything (2 minutes)

```bash
# Test one competitor
python main.py test "Acme Corp"

# If that works, run full analysis
python main.py run

# Check your Notion database - you should see new entries!
```

## ✅ Verification Checklist

After setup, verify everything works:

- [ ] `python main.py status` shows all components as "✓ Initialized"
- [ ] `python main.py test "Competitor Name"` succeeds for each competitor
- [ ] `python main.py run` completes without errors
- [ ] New pages appear in your Notion database
- [ ] Log file created in `logs/` directory

## 🎯 Next Steps

### Start Automation

```bash
# Start monthly scheduler (runs on 1st of each month at 9 AM)
python main.py schedule

# OR start test mode (runs every 2 minutes for testing)
python main.py schedule --test
```

### Customize Settings

Edit `config.yaml` to adjust:
- **Schedule**: Change day/time for monthly runs
- **Sensitivity**: Adjust `change_threshold` (0.15 = 85% similarity required)
- **Elements**: Add/remove what gets tracked

## 🚨 Common Setup Issues

### "OpenAI API error"
- **Check**: API key is correct in `.env`
- **Check**: You have credits in OpenAI account
- **Fix**: Add credits at https://platform.openai.com/usage

### "Notion API error"
- **Check**: Integration token is correct in `.env`
- **Check**: Database ID is correct in `.env`
- **Check**: Integration is connected to your database
- **Fix**: Reconnect integration: Database → ••• → Add connections

### "Failed to scrape website"
- **Check**: Website URL is accessible
- **Check**: CSS selectors are correct
- **Fix**: Test selectors in browser console
- **Fix**: Update selectors in `config.yaml`

### "No changes detected"
- **Normal**: If this is first run or no changes
- **Adjust**: Lower `change_threshold` in config if too insensitive
- **Check**: Selectors are capturing the right content

## 📞 Need Help?

1. **Check logs**: `cat logs/market_intel_$(date +%Y%m%d).log`
2. **Test specific parts**:
   - Test scraping: `python main.py test "Competitor"`
   - Check status: `python main.py status`
3. **Debug mode**: See troubleshooting section in README.md

## 🎉 You're Done!

Your market intelligence system is now ready to automatically track competitor changes every month. The system will:

- ✅ Scrape competitor websites monthly
- ✅ Analyze changes with AI
- ✅ Post updates to Notion
- ✅ Maintain historical data

**Set it and forget it!** 🚀