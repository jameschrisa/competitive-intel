# 📊 Notion Setup Guide

**Step-by-step guide to set up Notion integration for Market Intelligence**

## 🎯 Overview

This guide will help you:
1. Create a Notion database for market intelligence reports
2. Set up a Notion integration
3. Connect the integration to your database
4. Get the required API credentials

## 📋 Step 1: Create Notion Database

### Create the Database

1. **Open Notion** and navigate to your workspace
2. **Create a new page** called "Market Intelligence Dashboard"
3. **Add a database** by typing `/database` and selecting "Table - Full page"
4. **Name your database** "Competitor Tracking"

### Configure Database Properties

Your database needs these **exact columns** (property names matter):

| Property Name | Property Type | Required | Description |
|---------------|---------------|----------|-------------|
| `Competitor` | Title | ✅ | Name of the competitor (this is the default title column) |
| `Date` | Date | ✅ | When the analysis was performed |
| `Changes Detected` | Checkbox | ✅ | Whether significant changes were found |
| `Changed Elements` | Multi-select | ✅ | Which elements changed (headlines, pricing, etc.) |
| `Source URL` | URL | ✅ | Link to the competitor's website |

### Add the Properties

1. **Click the "+" button** next to the last column
2. **For each property above**:
   - Select the property type
   - Enter the exact property name
   - Click "Create"

### Optional: Customize Views

You can create helpful views:

**🚨 Recent Changes View**:
- Filter: `Changes Detected` is checked
- Sort: `Date` descending

**📊 By Competitor View**:
- Group by: `Competitor`
- Sort: `Date` descending

## 🔑 Step 2: Create Notion Integration

### Access Integration Settings

1. Go to **https://www.notion.so/my-integrations**
2. Click **"+ New integration"**

### Configure Integration

Fill in the integration details:

- **Name**: `Market Intelligence`
- **Logo**: (optional - you can upload a logo if desired)
- **Associated workspace**: Select your workspace where the database lives

### Capabilities

The default capabilities are sufficient:
- ✅ Read content
- ✅ Update content
- ✅ Insert content

### Submit and Get Token

1. Click **"Submit"**
2. **Copy the "Internal Integration Token"** (starts with `secret_`)
3. **Save this token** - you'll add it to your `.env` file

## 🔗 Step 3: Connect Integration to Database

### Share Database with Integration

1. **Go back to your Notion database**
2. **Click the "•••" button** (three dots) in the top right corner
3. **Select "Add connections"**
4. **Search for "Market Intelligence"** (your integration name)
5. **Select the integration** and click "Confirm"

### Verify Connection

You should see "Market Intelligence" listed under "Connections" in your database settings.

## 🆔 Step 4: Get Database ID

### Method 1: From URL

1. **Open your database** in Notion
2. **Copy the URL** from your browser address bar
3. **Extract the database ID** from the URL:

```
https://www.notion.so/workspace-name/DATABASE_ID?v=VIEW_ID
                                   ^^^^^^^^^^^
                                   This is your database ID
```

The database ID is a 32-character string that looks like: `a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6`

### Method 2: From Share Menu

1. **Click "Share"** in the top right of your database
2. **Click "Copy link"**
3. **Extract the database ID** from the copied URL

## 🔧 Step 5: Add to Environment File

Add your credentials to the `.env` file:

```env
# Notion Integration Token (from Step 2)
NOTION_TOKEN=secret_your-integration-token-here

# Notion Database ID (from Step 4)
NOTION_DATABASE_ID=your-database-id-here
```

## ✅ Step 6: Test Connection

Test that everything is working:

```bash
# Test the integration
python main.py status

# Should show:
# notion_api: ✓ Configured
```

Run a test analysis:

```bash
python main.py run
```

Check your Notion database - you should see new entries appear!

## 🎨 Step 7: Customize Your Database (Optional)

### Add Useful Properties

You can add additional properties to track more data:

| Property Name | Type | Purpose |
|---------------|------|---------|
| `Priority` | Select | Mark high-priority competitors |
| `Industry` | Select | Group by industry |
| `Last Updated` | Formula | Show days since last change |
| `Notes` | Text | Add manual observations |

### Create Templates

Create page templates for consistent formatting:

1. **Click "•••" → "Templates"**
2. **Create a new template**
3. **Add standard sections** like:
   - Executive Summary
   - Key Changes
   - Analysis Notes
   - Action Items

### Set Up Automations

If you have Notion Pro, you can create automations:

- **Slack notifications** when `Changes Detected` is checked
- **Email alerts** for high-priority competitors
- **Auto-archive** old entries after 6 months

## 📊 What You'll See in Notion

### Sample Database Entry

After the system runs, you'll see entries like:

| Competitor | Date | Changes Detected | Changed Elements | Source URL |
|------------|------|------------------|------------------|------------|
| Acme Corp | 2024-01-15 | ✅ | pricing_structure, headlines | https://acme.com |
| Beta Inc | 2024-01-15 | ❌ | | https://beta.com |

### Sample Page Content

Click on an entry to see the detailed analysis:

```
🚨 Marketing Intelligence Report: Acme Corp

⚠️ Significant changes detected in marketing messaging

## Changed Elements
pricing_structure, primary_headline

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

## 🚨 Troubleshooting

### "Notion API error: Unauthorized"
- **Check**: Integration token is correct in `.env`
- **Check**: Token starts with `secret_`
- **Fix**: Recreate integration and update token

### "Notion API error: Object not found"
- **Check**: Database ID is correct in `.env`
- **Check**: Integration is connected to database
- **Fix**: Reconnect integration: Database → ••• → Add connections

### "Notion API error: Validation failed"
- **Check**: Database has all required properties
- **Check**: Property names match exactly (case-sensitive)
- **Fix**: Add missing properties or fix names

### Pages Not Appearing
- **Check**: Database view filters
- **Check**: Integration has write permissions
- **Fix**: Clear filters or check integration capabilities

### Formatting Issues
- **Check**: Properties have correct types
- **Fix**: Change property types in database settings

## 💡 Tips for Better Organization

### Use Database Views

Create views for different purposes:
- **📈 Trending**: Show only entries with changes
- **📅 This Month**: Filter by current month
- **🏢 By Company**: Group by competitor
- **⚠️ Action Required**: Filter high-impact changes

### Set Up Notifications

Configure Notion to notify you:
1. **Database settings → Notifications**
2. **Enable notifications for**:
   - New pages added
   - Properties changed
   - When `Changes Detected` is checked

### Create Dashboards

Build overview dashboards with:
- **Summary charts** of change frequency
- **Quick links** to competitor websites
- **Recent updates** feed
- **Action items** for your team

## 🎉 You're All Set!

Your Notion database is now ready to receive automated market intelligence reports. The system will create detailed, formatted pages every time it detects competitor changes.

**Next**: Go back to the main setup guide to complete the system configuration.