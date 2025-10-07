# Market Intelligence Automation

Automated marketing research system that tracks competitor website changes and reports them to Notion.

## Features

- **Automated Web Scraping**: Extracts marketing content from competitor websites
- **AI-Powered Analysis**: Uses OpenAI to analyze marketing copy, positioning, and pricing
- **Change Detection**: Identifies significant changes in marketing messaging
- **Notion Integration**: Posts updates to your Notion workspace
- **Monthly Scheduling**: Runs automatically once per month
- **Local Storage**: Maintains historical snapshots in SQLite database

## Quick Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` and fill in your API keys:

```bash
cp .env.example .env
```

Edit `.env`:
```
OPENAI_API_KEY=your_openai_api_key_here
NOTION_TOKEN=your_notion_integration_token_here
NOTION_DATABASE_ID=your_notion_database_id_here
```

### 3. Configure Competitors
Edit `config.yaml` to add your competitors:

```yaml
competitors:
  - name: "Competitor A"
    url: "https://competitor-a.com"
    selectors:
      hero_headline: "h1"
      main_benefits: ".benefits, .value-props"
      pricing: ".pricing"

  - name: "Competitor B"
    url: "https://competitor-b.com"
    selectors:
      hero_headline: "h1, .hero-title"
      main_benefits: ".features"
      pricing: ".price, .pricing-section"
```

### 4. Setup Notion Database

1. Create a new Notion database with these properties:
   - **Competitor** (Title)
   - **Date** (Date)
   - **Changes Detected** (Checkbox)
   - **Changed Elements** (Multi-select)
   - **Source URL** (URL)

2. Create a Notion integration at https://www.notion.so/my-integrations
3. Share your database with the integration
4. Copy the integration token and database ID to your `.env` file

## Usage

### Run Analysis Once
```bash
python main.py run
```

### Start Monthly Scheduler
```bash
python main.py schedule
```

### Test Mode (runs every 2 minutes)
```bash
python main.py schedule --test
```

### Test Single Competitor
```bash
python main.py test "Competitor A"
```

### Check System Status
```bash
python main.py status
```

## What Gets Tracked

The system analyzes and tracks changes in:

- **Core benefit claims** - Main value propositions
- **Key features** - Product/service features
- **Pricing structure** - Pricing models and price points
- **Headlines** - Primary and secondary headlines
- **Positioning** - How they position themselves
- **Target audience** - Apparent customer segments
- **Competitive angle** - Unique differentiators

## Configuration Options

### Schedule Settings
```yaml
schedule:
  day: 1      # Day of month (1-31)
  hour: 9     # Hour (0-23)
  minute: 0   # Minute (0-59)
```

### Analysis Settings
```yaml
analysis:
  change_threshold: 0.15  # Minimum change to report (15% difference)
  track_elements:
    - hero_headline
    - main_benefits
    - pricing
    - key_features
```

### CSS Selectors

Configure CSS selectors for each competitor to extract the right content:

```yaml
selectors:
  hero_headline: "h1, .hero-title, .main-headline"
  main_benefits: ".benefits, .value-props, .features"
  pricing: ".pricing, .price, .pricing-section"
  key_features: ".features-list, .product-features"
```

## Maintenance

### Clean Up Old Data
```python
from src.market_intel import MarketIntelligence

market_intel = MarketIntelligence()
market_intel.cleanup_old_data(keep_per_competitor=20)
```

### View Change History
```python
history = market_intel.get_change_history("Competitor A", limit=5)
```

### Database Location
Data is stored in `data/snapshots.db` by default. You can change this in `config.yaml`:

```yaml
database:
  path: "custom/path/snapshots.db"
```

## Troubleshooting

### Common Issues

1. **"Failed to scrape website"**
   - Check if the website is accessible
   - Verify CSS selectors are correct
   - Test with: `python main.py test "Competitor Name"`

2. **"OpenAI API error"**
   - Verify your OpenAI API key is correct
   - Check your OpenAI account has credits

3. **"Notion API error"**
   - Ensure the integration has access to your database
   - Verify the database ID is correct
   - Check that required properties exist in your Notion database

4. **"No changes detected"**
   - This is normal if marketing copy hasn't changed
   - Adjust `change_threshold` in config if too sensitive/insensitive

### Logs

Logs are saved to `logs/market_intel_YYYYMMDD.log` and also displayed in console.

## Tech Stack

- **Python 3.8+**
- **BeautifulSoup4** - Web scraping
- **OpenAI API** - Content analysis
- **Notion API** - Change notifications
- **SQLite** - Data storage
- **APScheduler** - Task scheduling

## Security Notes

- Store API keys in `.env` file (never commit to git)
- The `.env` file is in `.gitignore` by default
- Be respectful with web scraping (2-second delays between requests)
- Monitor your OpenAI API usage for cost control

## License

MIT License - see LICENSE file for details.