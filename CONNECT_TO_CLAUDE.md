# Connect to Claude - Step by Step

Your SerpAPI key is already configured in `.env`, so you're ready to connect!

## Option 1: Claude Code (Recommended for You)

Since you're already using Claude Code, add this to your `.mcp.json`:

### Step 1: Create/Edit .mcp.json in Your Project Root

```bash
cd /Users/georgiosroros/claude_work/mcp_creator
```

Create or edit `.mcp.json`:

```json
{
  "mcpServers": {
    "serpapi-trends": {
      "command": "python",
      "args": [
        "-m",
        "serpapi_trends_mcp.server"
      ],
      "cwd": "/Users/georgiosroros/claude_work/mcp_creator/serpapi-trends-mcp",
      "env": {
        "SERPAPI_KEY": "d368965b88119dd66ed7dfe4083df1661cd1182ba04b85d0598e5ec03b036e1c"
      }
    }
  }
}
```

### Step 2: Reconnect Claude Code

```bash
# If Claude Code is running, restart it
# Or disconnect and reconnect the MCP server
```

### Step 3: Test It!

Ask Claude:
```
"Show me the top cities in Alabama for HVAC repair searches"
```

Claude will use the `get_interest_by_region` tool automatically!

---

## Option 2: Claude Desktop

### Step 1: Edit Claude Desktop Config

**macOS**:
```bash
nano ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

**Windows**:
```bash
notepad %APPDATA%\Claude\claude_desktop_config.json
```

### Step 2: Add This Configuration

```json
{
  "mcpServers": {
    "serpapi-trends": {
      "command": "python",
      "args": [
        "-m",
        "serpapi_trends_mcp.server"
      ],
      "cwd": "/Users/georgiosroros/claude_work/mcp_creator/serpapi-trends-mcp",
      "env": {
        "SERPAPI_KEY": "d368965b88119dd66ed7dfe4083df1661cd1182ba04b85d0598e5ec03b036e1c"
      }
    }
  }
}
```

### Step 3: Restart Claude Desktop

Completely quit and restart the Claude Desktop app.

### Step 4: Verify Connection

Look for the 🔌 icon in Claude Desktop showing "serpapi-trends" is connected.

---

## Example Questions to Ask Claude

Once connected, you can ask natural language questions:

### Geographic Analysis
```
"Which cities in Missouri have the highest search interest for furnace repair?"

"Show me the top 10 cities in Alabama for HVAC services"

"Compare HVAC interest between Tennessee and Alabama cities"
```

### Seasonal Trends
```
"Show me how furnace repair search interest has changed in Missouri over the past year"

"When does AC repair demand peak in Alabama?"

"Compare heating vs cooling service interest in St. Louis over the past 12 months"
```

### Keyword Research
```
"What related keywords should I target for furnace repair in Alabama?"

"Show me rising search queries for HVAC services"

"What are people searching for when they look for heating repair?"
```

### Strategic Planning
```
"Based on Google Trends, where should I focus my winter HVAC advertising budget between Alabama and Missouri?"

"What's the best service to advertise in Huntsville right now?"

"Create a priority list of cities for my heating service campaign"
```

---

## Available Tools

Once connected, Claude has access to these tools:

### 1. `get_interest_by_region`
Find which cities/regions have highest search interest
- Returns top cities ranked by interest (0-100)
- Supports COUNTRY, REGION, CITY, DMA levels

### 2. `get_interest_over_time`
See how search interest changes over time
- Shows seasonal patterns
- Compare multiple search terms
- Identify peak demand periods

### 3. `compare_services_in_cities`
Compare multiple services across multiple regions
- Quick multi-city comparison
- Helps prioritize markets

### 4. `get_related_queries`
Discover related search terms
- Top related queries
- Rising queries (fastest growing)
- Expand keyword targeting

---

## Resources Available

Claude can also browse reference data:

### `serpapi://us-states`
List of all US state codes (US-AL, US-MO, etc.)

### `serpapi://time-ranges`
Available time range options with recommendations

---

## Testing Without Claude Integration

You can also use the tools directly via Python:

```python
import asyncio
from serpapi_trends_mcp.client import SerpAPIClient

async def test():
    client = SerpAPIClient("d368965b88119dd66ed7dfe4083df1661cd1182ba04b85d0598e5ec03b036e1c")

    # Get interest by region
    result = await client.get_interest_by_region(
        query="hvac repair",
        resolution="CITY",
        geo="US-AL"
    )

    print(result)
    await client.close()

asyncio.run(test())
```

---

## Troubleshooting

### "MCP server not showing in Claude"

1. Check the `cwd` path is absolute (not relative)
2. Verify Python is in your PATH: `which python`
3. Restart Claude Desktop completely
4. Check Claude logs for errors

### "API key error"

1. Verify your key: `cat .env`
2. Test manually: `python test_connection.py`
3. Check you haven't exceeded free tier (100 searches/month)

### "No data returned"

1. Try a longer time range: `"today 12-m"` instead of `"today 3-m"`
2. Try a broader geographic area: `"US"` instead of `"US-AL"`
3. Some niche terms may have insufficient search volume

---

## Quick Start Command

If you're using Claude Code, you can also connect via CLI:

```bash
cd /Users/georgiosroros/claude_work/mcp_creator/serpapi-trends-mcp

claude mcp add serpapi-trends \
  --command "python" \
  --args "-m serpapi_trends_mcp.server" \
  --env SERPAPI_KEY=d368965b88119dd66ed7dfe4083df1661cd1182ba04b85d0598e5ec03b036e1c
```

---

## What Happens When Connected?

1. **Claude sees the tools**: All 4 tools become available
2. **Claude sees the resources**: State codes and time ranges
3. **Claude understands context**: Built-in instructions explain what each tool does
4. **You ask questions**: Use natural language
5. **Claude uses tools automatically**: Picks the right tool for your question
6. **You get insights**: Claude formats the data into actionable recommendations

---

## Example Conversation

**You**: "I need to decide where to advertise HVAC services in Alabama for winter. What does Google Trends show?"

**Claude** (using tools automatically):
```
Let me check the Google Trends data for Alabama...

[Uses get_interest_by_region with query="hvac repair", geo="US-AL"]
[Uses get_interest_over_time to check seasonal patterns]
[Uses get_related_queries to find keywords]

Based on the data:

Top Cities:
1. Trussville (100/100) - Highest interest
2. Birmingham (54/100)
3. Vestavia Hills (50/100)

Seasonal Insight:
Furnace repair interest is growing but AC repair still dominates.
This is transitional - expect furnace to overtake by December.

Keywords to Use:
- "gas furnace repair near me" (BREAKOUT - 250% growth!)
- "furnace repair near me"

Recommendation:
Focus your budget on Trussville and Birmingham. Use both AC and
furnace messaging now, then pivot fully to heating by mid-December.
```

---

**You're all set!** 🎉

Your API key is configured, the server is ready, and you just need to connect Claude to start getting insights.
