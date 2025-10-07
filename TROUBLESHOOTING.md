# 🔧 Troubleshooting Guide

**Complete guide to diagnosing and fixing common issues with Market Intelligence automation**

## 🚨 Quick Diagnostic Commands

Start with these commands to identify the issue:

```bash
# Check system status
python main.py status

# Test single competitor
python main.py test "Competitor Name"

# Check recent logs
tail -50 logs/market_intel_$(date +%Y%m%d).log

# Verify environment setup
python -c "
import os
required = ['OPENAI_API_KEY', 'NOTION_TOKEN', 'NOTION_DATABASE_ID']
for key in required:
    print(f'{key}: {'✓' if os.getenv(key) else '✗ MISSING'}')
"
```

## 🔍 Common Issues by Category

### 📱 Scraping Issues

#### "Failed to scrape website"

**Symptoms**:
- Test command returns empty data
- Log shows "Failed to scrape {competitor}"
- Website content not captured

**Diagnosis**:
```bash
# Test specific competitor
python main.py test "Competitor Name"

# Check if website is accessible
curl -I https://competitor-website.com

# Test selectors in browser console
# Go to website and run:
document.querySelector("h1")?.textContent
```

**Common Causes & Solutions**:

1. **Website blocks bots**
   ```yaml
   # Solution: Update user agent in .env
   USER_AGENT=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36
   ```

2. **Wrong CSS selectors**
   ```bash
   # Debug selectors
   python -c "
   from src.scraper import WebScraper
   scraper = WebScraper()
   data = scraper.scrape_website('https://website.com', {'test': 'h1'})
   print(data)
   "
   ```

3. **Website structure changed**
   - Right-click → Inspect Element
   - Find new selectors
   - Update `config.yaml`

4. **Network/DNS issues**
   ```bash
   # Test connectivity
   ping competitor-website.com
   nslookup competitor-website.com
   ```

#### "Empty content extracted"

**Symptoms**:
- Scraping succeeds but returns empty strings
- No errors in logs

**Solutions**:
```yaml
# Be more specific with selectors
selectors:
  # ❌ Too broad
  hero_headline: "div"

  # ✅ More specific
  hero_headline: "h1, .hero-title, .main-headline"
```

#### "Too much noise in extracted content"

**Symptoms**:
- Content includes navigation, footer text
- Analysis quality is poor

**Solutions**:
```yaml
# Target specific sections
selectors:
  # ❌ Gets everything
  main_benefits: "p"

  # ✅ Targets specific area
  main_benefits: ".benefits-section p, .value-props .description"
```

### 🤖 AI Analysis Issues

#### "OpenAI API error"

**Symptoms**:
- "Error analyzing content" in logs
- API authentication errors
- Rate limit errors

**Diagnosis**:
```bash
# Test API key
python -c "
import openai
import os
client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
try:
    response = client.chat.completions.create(
        model='gpt-4',
        messages=[{'role': 'user', 'content': 'Hello'}],
        max_tokens=10
    )
    print('✓ OpenAI API working')
except Exception as e:
    print(f'✗ API Error: {e}')
"
```

**Common Causes & Solutions**:

1. **Invalid API key**
   - Check key in `.env` starts with `sk-`
   - Verify key at https://platform.openai.com/api-keys

2. **No credits/billing**
   - Check usage at https://platform.openai.com/usage
   - Add payment method if needed

3. **Rate limits**
   - Wait and retry
   - Reduce number of competitors analyzed simultaneously

4. **Model access issues**
   ```python
   # In src/analyzer.py, try changing model
   response = self.client.chat.completions.create(
       model="gpt-3.5-turbo",  # Instead of gpt-4
       # ... rest of parameters
   )
   ```

#### "Analysis returns empty/poor results"

**Symptoms**:
- AI analysis has empty fields
- Poor quality extraction

**Solutions**:
1. **Improve scraped content quality** (better selectors)
2. **Add more context** to AI prompt
3. **Check content length** isn't too long/short

### 📊 Notion Integration Issues

#### "Notion API error: Unauthorized"

**Symptoms**:
- "Error posting to Notion" in logs
- Authentication failed errors

**Diagnosis**:
```bash
# Test Notion connection
python -c "
from notion_client import Client
import os
client = Client(auth=os.getenv('NOTION_TOKEN'))
try:
    db = client.databases.retrieve(database_id=os.getenv('NOTION_DATABASE_ID'))
    print('✓ Notion connection working')
except Exception as e:
    print(f'✗ Notion Error: {e}')
"
```

**Solutions**:
1. **Check integration token**
   - Verify token in `.env` starts with `secret_`
   - Recreate integration if needed

2. **Reconnect integration to database**
   - Database → ••• → Add connections
   - Select your integration

#### "Notion API error: Object not found"

**Symptoms**:
- Database not found errors
- Invalid database ID

**Solutions**:
1. **Verify database ID**
   ```bash
   # Extract from URL: https://notion.so/workspace/DATABASE_ID?v=...
   # Should be 32-character string
   ```

2. **Check database permissions**
   - Integration must have access to database
   - Database must be shared with integration

#### "Notion API error: Validation failed"

**Symptoms**:
- Property validation errors
- Missing required properties

**Solutions**:
1. **Verify database properties**
   - Required: Competitor (Title), Date (Date), Changes Detected (Checkbox), Changed Elements (Multi-select), Source URL (URL)
   - Property names must match exactly (case-sensitive)

2. **Check property types**
   ```bash
   # In Notion database settings, ensure:
   # - Competitor: Title type
   # - Date: Date type
   # - Changes Detected: Checkbox type
   # - Changed Elements: Multi-select type
   # - Source URL: URL type
   ```

### ⏰ Scheduling Issues

#### "Scheduler not running"

**Symptoms**:
- No automatic runs
- No log entries

**Diagnosis**:
```bash
# Check if scheduler is running
ps aux | grep "python.*schedule"

# For systemd service
sudo systemctl status market-intel
```

**Solutions**:
1. **Manual start**
   ```bash
   python main.py schedule
   ```

2. **Check schedule configuration**
   ```yaml
   # In config.yaml
   schedule:
     day: 1    # Valid: 1-31
     hour: 9   # Valid: 0-23
     minute: 0 # Valid: 0-59
   ```

3. **Service issues** (if using systemd)
   ```bash
   # Restart service
   sudo systemctl restart market-intel

   # Check logs
   sudo journalctl -u market-intel -f
   ```

#### "Scheduler stops unexpectedly"

**Symptoms**:
- Scheduler starts but stops after some time
- Process not found

**Solutions**:
1. **Check for errors in logs**
   ```bash
   tail -100 logs/market_intel_$(date +%Y%m%d).log
   ```

2. **Memory issues**
   ```bash
   # Check system resources
   free -h
   df -h
   ```

3. **Use process manager**
   ```bash
   # Install supervisor
   sudo apt install supervisor

   # Create config file
   sudo nano /etc/supervisor/conf.d/market-intel.conf
   ```

### 💾 Database Issues

#### "Database locked" or "Database is locked"

**Symptoms**:
- SQLite database locked errors
- Can't save snapshots

**Solutions**:
1. **Check for running processes**
   ```bash
   # Kill any hanging processes
   pkill -f "python.*main.py"
   ```

2. **Check file permissions**
   ```bash
   # Ensure database directory is writable
   chmod 755 data/
   chmod 644 data/snapshots.db
   ```

3. **Database corruption**
   ```bash
   # Check database integrity
   sqlite3 data/snapshots.db "PRAGMA integrity_check;"

   # If corrupted, restore from backup or start fresh
   mv data/snapshots.db data/snapshots.db.backup
   ```

#### "No space left on device"

**Symptoms**:
- Can't create new snapshots
- Disk space errors

**Solutions**:
1. **Clean up old data**
   ```python
   python -c "
   from src.market_intel import MarketIntelligence
   mi = MarketIntelligence()
   mi.cleanup_old_data(keep_per_competitor=10)
   "
   ```

2. **Check disk usage**
   ```bash
   df -h
   du -sh data/ logs/
   ```

3. **Rotate logs**
   ```bash
   # Clean old logs
   find logs/ -name "*.log" -mtime +30 -delete
   ```

### 🔧 Environment Issues

#### "Module not found" errors

**Symptoms**:
- ImportError when running
- Missing dependencies

**Solutions**:
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check Python version
python --version  # Should be 3.8+

# Check if in virtual environment
which python
```

#### "Environment variable not set"

**Symptoms**:
- Missing API key errors
- Configuration errors

**Solutions**:
```bash
# Check .env file exists
ls -la .env

# Verify content
cat .env

# Load manually and test
source .env
echo $OPENAI_API_KEY
```

#### "Permission denied" errors

**Symptoms**:
- Can't write to files
- Can't create directories

**Solutions**:
```bash
# Fix permissions
chmod +x main.py
chmod 755 data/ logs/
chmod 644 config.yaml .env

# Check ownership
ls -la data/ logs/
```

## 🔍 Advanced Debugging

### Enable Debug Logging

```python
# Create debug_run.py
import logging
logging.basicConfig(level=logging.DEBUG)

from src.market_intel import run_market_intelligence
results = run_market_intelligence()
print("Results:", results)
```

### Test Individual Components

```python
# test_components.py
import os
from src.config import Config
from src.scraper import WebScraper
from src.analyzer import ContentAnalyzer
from src.database import SnapshotDatabase
from src.notion_client import NotionReporter

# Test configuration
try:
    config = Config()
    print("✓ Config loaded")
except Exception as e:
    print(f"✗ Config error: {e}")

# Test scraper
try:
    scraper = WebScraper()
    data = scraper.scrape_website("https://example.com", {"title": "h1"})
    print("✓ Scraper working")
except Exception as e:
    print(f"✗ Scraper error: {e}")

# Test analyzer
try:
    analyzer = ContentAnalyzer(os.getenv('OPENAI_API_KEY'))
    analysis = analyzer.analyze_marketing_content({"hero_headline": "Test"})
    print("✓ Analyzer working")
except Exception as e:
    print(f"✗ Analyzer error: {e}")

# Test database
try:
    db = SnapshotDatabase("data/test.db")
    print("✓ Database working")
except Exception as e:
    print(f"✗ Database error: {e}")

# Test Notion
try:
    notion = NotionReporter(os.getenv('NOTION_TOKEN'), os.getenv('NOTION_DATABASE_ID'))
    success = notion.create_database_if_needed()
    print("✓ Notion working" if success else "✗ Notion access issue")
except Exception as e:
    print(f"✗ Notion error: {e}")
```

### Network Debugging

```bash
# Test connectivity to APIs
curl -I https://api.openai.com
curl -I https://api.notion.com

# Test DNS resolution
nslookup api.openai.com
nslookup api.notion.com

# Check for proxy/firewall issues
wget -O /dev/null https://api.openai.com

# Test from Python
python -c "
import requests
try:
    r = requests.get('https://api.openai.com', timeout=10)
    print(f'OpenAI API: {r.status_code}')
except Exception as e:
    print(f'OpenAI API error: {e}')
"
```

## 📋 Systematic Troubleshooting Process

### Step 1: Identify the Stage

```
1. Configuration Loading → Check config.yaml, .env
2. Web Scraping → Check selectors, network
3. AI Analysis → Check OpenAI API, content quality
4. Change Detection → Check threshold, previous data
5. Notion Posting → Check Notion API, database setup
6. Data Storage → Check database, permissions
```

### Step 2: Isolate the Issue

```bash
# Test each stage individually
python main.py status           # Stage 1
python main.py test "Competitor" # Stages 1-3
python main.py run              # All stages
```

### Step 3: Gather Information

```bash
# Collect diagnostic info
echo "=== System Info ===" > debug_info.txt
python --version >> debug_info.txt
pip list >> debug_info.txt

echo "=== Configuration ===" >> debug_info.txt
python main.py status >> debug_info.txt

echo "=== Recent Logs ===" >> debug_info.txt
tail -50 logs/market_intel_$(date +%Y%m%d).log >> debug_info.txt

echo "=== Environment ===" >> debug_info.txt
env | grep -E "(OPENAI|NOTION)" >> debug_info.txt
```

### Step 4: Check Dependencies

```bash
# Verify all dependencies work
python -c "
imports = [
    'requests', 'beautifulsoup4', 'openai', 'notion_client',
    'apscheduler', 'python-dotenv', 'lxml', 'yaml'
]
for imp in imports:
    try:
        __import__(imp.replace('-', '_'))
        print(f'✓ {imp}')
    except ImportError as e:
        print(f'✗ {imp}: {e}')
"
```

## 🆘 Getting Help

### Before Asking for Help

1. **Run full diagnostics**:
   ```bash
   python main.py status > status.txt
   python main.py test "First Competitor" > test.txt
   tail -100 logs/market_intel_$(date +%Y%m%d).log > recent_logs.txt
   ```

2. **Gather system info**:
   ```bash
   python --version
   pip list | grep -E "(openai|notion|beautifulsoup|requests)"
   uname -a  # Linux/Mac
   ```

3. **Try minimal reproduction**:
   - Test with just one competitor
   - Use simple selectors
   - Check each component individually

### Error Report Template

```
## Issue Description
[Describe what you're trying to do and what's happening instead]

## Error Messages
[Copy exact error messages from logs]

## Configuration
- Python version:
- Operating system:
- Deployment method: [Local/VPS/Docker/etc.]

## Steps to Reproduce
1.
2.
3.

## What I've Tried
- [ ] Checked logs
- [ ] Ran python main.py status
- [ ] Tested individual competitor
- [ ] Verified API keys
- [ ] Checked selectors in browser

## Diagnostic Output
```
[Paste output from diagnostic commands]
```
```

### Self-Help Resources

1. **Check logs first**: `logs/market_intel_YYYYMMDD.log`
2. **Test components**: Use the test commands above
3. **Verify setup**: Follow setup guide step by step
4. **Check examples**: Review EXAMPLES.md for selector patterns
5. **Search issues**: Common problems are documented here

## 🎯 Prevention Tips

### Regular Maintenance

```bash
# Weekly checks
python main.py status
du -sh data/ logs/

# Monthly cleanup
python -c "
from src.market_intel import MarketIntelligence
mi = MarketIntelligence()
mi.cleanup_old_data()
"

# Update dependencies quarterly
pip list --outdated
pip install -r requirements.txt --upgrade
```

### Monitoring Setup

```bash
# Add to crontab for health monitoring
0 10 * * * cd /path/to/market-intel && python -c "
from src.database import SnapshotDatabase
import sys
from datetime import datetime, timedelta
db = SnapshotDatabase('data/snapshots.db')
recent = db.get_change_history(limit=1)
if not recent or (datetime.now() - datetime.fromisoformat(recent[0]['detected_at'].replace('Z', '+00:00'))).days > 35:
    print('WARNING: No recent market intel data')
    sys.exit(1)
print('Market intel system healthy')
"
```

Your system should now be much more reliable and easier to debug! 🎉