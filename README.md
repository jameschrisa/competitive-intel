# 🔍 Market Intelligence Automation

**Automated competitor marketing research that tracks website changes and reports them to Notion**

Stop manually checking competitor websites every month! This system automatically scrapes competitor sites, uses AI to analyze their marketing messaging, detects changes, and posts updates to your Notion workspace.

## 📋 Table of Contents

- [🎯 What This Does](#-what-this-does)
- [⚡ Quick Start](#-quick-start)
- [🔧 Detailed Setup](#-detailed-setup)
- [🚀 Usage](#-usage)
- [⚙️ Configuration](#️-configuration)
- [🔍 What Gets Tracked](#-what-gets-tracked)
- [📊 Notion Integration](#-notion-integration)
- [🛠 Maintenance](#-maintenance)
- [❓ Troubleshooting](#-troubleshooting)
- [🏗 Architecture](#-architecture)

## 🎯 What This Does

**The Problem**: Manually tracking competitor marketing changes is time-consuming and often missed.

**The Solution**: This system automatically:

1. **Scrapes competitor websites** monthly using smart CSS selectors
2. **Analyzes content with AI** to extract marketing intelligence
3. **Detects meaningful changes** in positioning, pricing, features
4. **Posts updates to Notion** with detailed change analysis
5. **Maintains historical data** for trend analysis

**Key Benefits**:
- ✅ **Set-and-forget automation** - runs monthly without intervention
- ✅ **AI-powered analysis** - understands marketing context, not just text changes
- ✅ **Notion integration** - updates go directly to your workspace
- ✅ **Low maintenance** - minimal dependencies, local storage
- ✅ **Customizable** - configure what to track per competitor

## ⚡ Quick Start

### Prerequisites
- Python 3.8+
- OpenAI API key
- Notion account with integration setup

### 5-Minute Setup

1. **Clone and install**:
```bash
git clone <your-repo>
cd MarketIntel
pip install -r requirements.txt
```

2. **Setup environment**:
```bash
cp .env.example .env
# Edit .env with your API keys (see setup guide below)
```

3. **Configure competitors**:
```bash
# Edit config.yaml with your competitor websites
```

4. **Test it works**:
```bash
python main.py run
```

5. **Start monthly automation**:
```bash
python main.py schedule
```

That's it! The system will now run automatically every month.

## 🔧 Detailed Setup

### Step 1: Environment Setup

Create your `.env` file:

```bash
cp .env.example .env
```

Fill in your API credentials:

```env
# OpenAI API Key (get from https://platform.openai.com/api-keys)
OPENAI_API_KEY=sk-your-openai-key-here

# Notion Integration Token (see Notion setup below)
NOTION_TOKEN=secret_your-notion-integration-token

# Notion Database ID (see Notion setup below)
NOTION_DATABASE_ID=your-database-id-here

# Optional: Custom user agent for web scraping
USER_AGENT=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36
```

### Step 2: Notion Setup

#### Create Notion Database

1. In Notion, create a new database with these **exact properties**:

| Property Name | Type | Required |
|---------------|------|----------|
| Competitor | Title | ✅ |
| Date | Date | ✅ |
| Changes Detected | Checkbox | ✅ |
| Changed Elements | Multi-select | ✅ |
| Source URL | URL | ✅ |

#### Create Notion Integration

1. Go to https://www.notion.so/my-integrations
2. Click **"+ New integration"**
3. Name it "Market Intelligence"
4. Select your workspace
5. Click **"Submit"**
6. Copy the **"Internal Integration Token"** → this is your `NOTION_TOKEN`

#### Connect Integration to Database

1. Open your Notion database
2. Click **"•••"** menu → **"+ Add connections"**
3. Search for "Market Intelligence" and select it
4. Click **"Confirm"**

#### Get Database ID

1. Open your database in Notion
2. Copy the URL - it looks like: `https://notion.so/workspace/DATABASE_ID?v=...`
3. Extract the `DATABASE_ID` part → this is your `NOTION_DATABASE_ID`

### Step 3: Configure Competitors

Edit `config.yaml` to add your competitors:

```yaml
competitors:
  - name: "Competitor A"
    url: "https://competitor-a.com"
    selectors:
      hero_headline: "h1"
      main_benefits: ".benefits, .value-props"
      pricing: ".pricing"
      key_features: ".features"

  - name: "Competitor B"
    url: "https://competitor-b.com"
    selectors:
      hero_headline: "h1, .hero-title"
      main_benefits: ".features-list"
      pricing: ".price, .pricing-section"
      key_features: ".product-features"
```

#### Finding CSS Selectors

Use browser developer tools to find the right selectors:

1. Right-click on the content you want to track
2. Select **"Inspect Element"**
3. Find a selector that captures the content
4. Test with: `document.querySelector("your-selector")`

**Selector Tips**:
- Use multiple selectors separated by commas: `"h1, .hero-title"`
- Target containers that hold the content: `".benefits-section"`
- Be specific enough to avoid noise: `".pricing .price"` vs just `".price"`

## 🚀 Usage

### Run Analysis Once
```bash
python main.py run
```
Perfect for testing or manual runs.

### Start Monthly Scheduler
```bash
python main.py schedule
```
Runs automatically on the 1st of every month at 9 AM.

### Test Mode (Every 2 Minutes)
```bash
python main.py schedule --test
```
Great for testing - runs every 2 minutes instead of monthly.

### Test Single Competitor
```bash
python main.py test "Competitor A"
```
Test scraping and analysis for one competitor without saving data.

### Check System Status
```bash
python main.py status
```
Shows configuration, database stats, and component health.

### View Logs
```bash
tail -f logs/market_intel_$(date +%Y%m%d).log
```

## ⚙️ Configuration

### Schedule Settings

```yaml
schedule:
  day: 1      # Day of month to run (1-31)
  hour: 9     # Hour to run (0-23, 24-hour format)
  minute: 0   # Minute to run (0-59)
```

### Analysis Settings

```yaml
analysis:
  # How different content needs to be to report as "changed"
  # 0.15 = report if less than 85% similar
  change_threshold: 0.15

  # What elements to track for changes
  track_elements:
    - hero_headline
    - main_benefits
    - pricing
    - key_features
```

### Database Settings

```yaml
database:
  path: "data/snapshots.db"  # Where to store historical data
```

### Advanced Competitor Configuration

```yaml
competitors:
  - name: "Advanced Example"
    url: "https://example.com"
    selectors:
      # Multiple selectors for the same element
      hero_headline: "h1, .hero-title, .main-headline"

      # Target specific sections
      main_benefits: ".benefits-section .benefit-item"

      # Combine multiple pricing areas
      pricing: ".pricing-table, .price-box, .subscription-pricing"

      # Feature lists
      key_features: ".features-grid .feature, .product-features li"
```

## 🔍 What Gets Tracked

The AI analyzes each competitor website and extracts:

### 📢 **Marketing Headlines**
- Primary hero headline
- Secondary headlines
- Call-to-action text

### 💎 **Core Benefits & Value Props**
- Main value propositions
- Benefit statements
- Unique selling points

### ⚙️ **Key Features**
- Product features
- Service offerings
- Capabilities

### 💰 **Pricing Structure**
- Pricing model (subscription, one-time, freemium, etc.)
- Specific price points
- Pricing tiers
- Special offers

### 🎯 **Positioning & Strategy**
- Market positioning
- Target audience
- Competitive differentiation
- Brand messaging

### 📊 **Change Detection**

The system reports changes when:
- Headlines are significantly different
- New benefits or features are added/removed
- Pricing changes or new tiers appear
- Positioning shifts detected
- Overall messaging tone changes

## 📊 Notion Integration

### What Gets Posted

When changes are detected, a new page is created with:

**📋 Summary Section**:
- ⚠️ Alert if changes detected
- List of changed elements
- Similarity scores

**🔄 Change Details**:
- Before/after comparison for each changed element
- Confidence scores for changes

**📈 Current Analysis**:
- Latest marketing intelligence
- Core benefits, features, pricing
- Current positioning

### Example Notion Update

```
🚨 Marketing Intelligence Report: Competitor A

⚠️ Significant changes detected in marketing messaging

## Changed Elements
primary_headline, pricing_structure

## 🔄 Primary Headline
Previous: "The Best Project Management Tool"
Current: "AI-Powered Project Management for Modern Teams"
Similarity: 45%

## 🔄 Pricing Structure
Added: Enterprise tier at $49/user/month
Removed: Basic tier

## 📈 Current Marketing Analysis
💡 Core Benefits: AI automation, team collaboration, project tracking
📢 Primary Headline: AI-Powered Project Management for Modern Teams
🎯 Positioning: AI-first project management for tech-savvy teams
💰 Pricing: Starter $19/user, Pro $39/user, Enterprise $49/user
```

## 🛠 Maintenance

### Automatic Cleanup

The system automatically manages data:
- Keeps last 20 snapshots per competitor
- Logs rotate daily
- Database auto-optimizes

### Manual Cleanup

```python
# Clean up old snapshots (keep 10 per competitor)
python -c "
from src.market_intel import MarketIntelligence
mi = MarketIntelligence()
mi.cleanup_old_data(keep_per_competitor=10)
"
```

### View Historical Data

```python
# View change history
python -c "
from src.market_intel import MarketIntelligence
mi = MarketIntelligence()
history = mi.get_change_history('Competitor A', limit=5)
for record in history:
    print(f'{record['detected_at']}: {record['change_summary']}')
"
```

### Database Location

Data stored in: `data/snapshots.db`

Backup this file to preserve historical data.

### Log Files

Logs stored in: `logs/market_intel_YYYYMMDD.log`

- Daily log rotation
- All activities logged
- Error details for debugging

## ❓ Troubleshooting

### Common Issues

#### "Failed to scrape website"

**Possible causes**:
- Website blocks bots
- CSS selectors are wrong
- Website structure changed
- Network issues

**Solutions**:
```bash
# Test specific competitor
python main.py test "Competitor Name"

# Check if selectors still work in browser console:
document.querySelector("your-selector")

# Update selectors in config.yaml if needed
```

#### "OpenAI API error"

**Possible causes**:
- Invalid API key
- No credits remaining
- Rate limits

**Solutions**:
- Check API key in `.env`
- Verify account has credits at https://platform.openai.com/usage
- Check rate limits in OpenAI dashboard

#### "Notion API error"

**Possible causes**:
- Integration not connected to database
- Wrong database ID
- Missing database properties

**Solutions**:
```bash
# Verify database has all required properties:
# - Competitor (Title)
# - Date (Date)
# - Changes Detected (Checkbox)
# - Changed Elements (Multi-select)
# - Source URL (URL)

# Re-connect integration to database:
# Database → ••• → Add connections → Select integration
```

#### "No changes detected" (but you see changes)

**Possible causes**:
- Change threshold too low
- Changes not in tracked elements
- CSS selectors missing content

**Solutions**:
```yaml
# Lower threshold in config.yaml (more sensitive)
analysis:
  change_threshold: 0.10  # was 0.15

# Add more tracked elements
track_elements:
  - hero_headline
  - main_benefits
  - pricing
  - key_features
  - meta_description  # Add this
```

#### System won't start

**Possible causes**:
- Missing dependencies
- Python version issues
- Environment setup

**Solutions**:
```bash
# Check Python version
python --version  # Should be 3.8+

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check environment file
cat .env  # Should have all required keys
```

### Debug Mode

Enable detailed logging:

```bash
# Run with debug logging
python -c "
import logging
logging.basicConfig(level=logging.DEBUG)
from src.market_intel import run_market_intelligence
run_market_intelligence()
"
```

### Getting Help

1. **Check logs**: `logs/market_intel_YYYYMMDD.log`
2. **Test components**: `python main.py test "Competitor"`
3. **Verify config**: `python main.py status`
4. **Check network**: Can you access competitor websites manually?

## 🏗 Architecture

### Tech Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Web Scraping** | BeautifulSoup + Requests | Extract website content |
| **AI Analysis** | OpenAI GPT-4 | Understand marketing context |
| **Change Detection** | Custom similarity algorithm | Identify meaningful changes |
| **Notifications** | Notion API | Post updates to workspace |
| **Scheduling** | APScheduler | Monthly automation |
| **Storage** | SQLite | Local historical data |
| **Configuration** | YAML + dotenv | Easy setup and maintenance |

### System Flow

```
1. Scheduler triggers → Monthly run
2. For each competitor:
   a. Scrape website content
   b. AI analyzes marketing elements
   c. Compare with previous snapshot
   d. Detect changes above threshold
   e. Save snapshot to database
   f. Post changes to Notion
3. Cleanup old data
4. Wait until next month
```

### File Structure

```
MarketIntel/
├── main.py                 # CLI entry point
├── requirements.txt        # Python dependencies
├── config.yaml            # Competitor configuration
├── .env                   # API keys (create from .env.example)
├── README.md              # This file
├── src/
│   ├── __init__.py        # Package init
│   ├── market_intel.py    # Main orchestrator
│   ├── scraper.py         # Web scraping logic
│   ├── analyzer.py        # AI content analysis
│   ├── database.py        # SQLite data management
│   ├── notion_client.py   # Notion API integration
│   ├── scheduler.py       # Task scheduling
│   ├── config.py          # Configuration management
│   └── logger.py          # Logging system
├── data/                  # Database files (auto-created)
├── logs/                  # Log files (auto-created)
└── .gitignore            # Git ignore rules
```

### Why This Architecture?

**✅ Simple to deploy**: Single Python application, no complex infrastructure

**✅ Easy to maintain**: Minimal dependencies, clear separation of concerns

**✅ Reliable**: Local storage, comprehensive error handling, automatic retries

**✅ Scalable**: Add competitors by editing config, no code changes needed

**✅ Secure**: API keys in environment, no credentials in code

---

## 🎉 You're Ready!

The system is now set up and ready to automatically track your competitors' marketing changes. It will:

- Run automatically every month
- Analyze competitor websites with AI
- Detect meaningful changes in messaging
- Post detailed updates to your Notion workspace
- Maintain historical data for trend analysis

**Next Steps**:
1. Add your competitors to `config.yaml`
2. Run `python main.py test "Competitor Name"` to verify scraping works
3. Run `python main.py run` to do a full analysis
4. Start the scheduler with `python main.py schedule`
5. Check your Notion database for updates!

**Questions?** Check the troubleshooting section or examine the log files for detailed debugging information.