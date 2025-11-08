# Quick Start Guide: HVAC Market Analysis

Get up and running in 5 minutes to analyze your target markets.

## 1. Get Your SerpAPI Key (2 minutes)

1. Go to https://serpapi.com/users/sign_up
2. Sign up for a free account (100 searches/month free)
3. Get your API key from https://serpapi.com/manage-api-key

## 2. Install & Configure (1 minute)

```bash
# Navigate to the directory
cd serpapi-trends-mcp

# Install dependencies
pip install -r requirements.txt

# Set up your API key
cp .env.example .env
# Edit .env and add: SERPAPI_KEY=your-key-here
```

## 3. Test with Example Script (2 minutes)

Run the included HVAC market analysis example:

```bash
python examples/analyze_hvac_markets.py
```

This will show you:
- Top cities in Alabama and Missouri for HVAC services
- Seasonal trends for heating vs cooling
- Related search queries
- Actionable recommendations

## 4. Connect to Claude (2 minutes)

### Option A: Claude Desktop

Edit your Claude Desktop config:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "serpapi-trends": {
      "command": "python",
      "args": ["-m", "serpapi_trends_mcp.server"],
      "cwd": "/absolute/path/to/serpapi-trends-mcp",
      "env": {
        "SERPAPI_KEY": "your-api-key-here"
      }
    }
  }
}
```

Restart Claude Desktop.

### Option B: Claude Code

Add to your project's `.mcp.json` or use:

```bash
claude mcp add serpapi-trends \
  --command "python -m serpapi_trends_mcp.server" \
  --cwd "/absolute/path/to/serpapi-trends-mcp" \
  --env SERPAPI_KEY=your-key-here
```

## 5. Ask Claude Your Questions

Now you can ask Claude questions like:

```
"Which cities in Alabama have the highest search interest for HVAC services?"

"Compare furnace repair vs heat pump repair interest in Huntsville and St. Louis"

"Show me seasonal trends for heating services in Missouri over the past year"

"What related services should I include in my HVAC marketing campaign?"

"Based on Google Trends data, where should I focus my winter advertising budget?"
```

## Example Queries for Your Business

### Research Phase

```
"Show me the top 10 cities in Alabama ranked by HVAC repair search interest"

"What's the search trend for furnace repair in Missouri over the past 12 months?"

"Compare interest in heat pump repair vs furnace repair in Alabama"
```

### Analysis Phase

```
"When does demand for heating services peak in St. Louis?"

"What cities in Alabama show the strongest interest in emergency HVAC services?"

"Find related search terms for 'furnace repair' in my target markets"
```

### Decision Phase

```
"Based on search trends, which 5 cities should I target for winter HVAC ads?"

"Create a priority list for our heating service marketing budget allocation"

"What services should we advertise in Huntsville vs St. Louis this winter?"
```

## Understanding the Output

### Interest Scores (0-100)

- **100** = Peak popularity (highest interest)
- **75-99** = Very high interest - prime target
- **50-74** = High interest - good target
- **25-49** = Moderate interest - consider
- **0-24** = Low interest - deprioritize

### Time Ranges

- **today 3-m** (3 months): Current market conditions ✅ Recommended for tactical decisions
- **today 12-m** (1 year): Full seasonal patterns ✅ Recommended for strategic planning
- **today 5-y** (5 years): Long-term trends

### Geographic Codes

- **US** = Entire United States
- **US-AL** = Alabama
- **US-MO** = Missouri
- **US-TN** = Tennessee

Use `CITY` resolution to get specific cities within each state.

## Available Tools

Once connected to Claude, you have access to:

1. **get_interest_by_region** - Find top cities/regions
2. **get_interest_over_time** - Analyze seasonal patterns
3. **compare_services_in_cities** - Compare multiple services across locations
4. **get_related_queries** - Discover new keywords

## Troubleshooting

### "Missing SERPAPI_KEY"
→ Check your `.env` file has `SERPAPI_KEY=your-key`

### "401 Unauthorized"
→ Verify your API key is correct at https://serpapi.com/manage-api-key

### "No data returned"
→ Try a longer time range like "today 12-m"

### Server not in Claude
→ Check the `cwd` path is absolute and restart Claude Desktop

## Next Steps

1. **Run the example script** to see your market data
2. **Connect to Claude** to ask questions interactively
3. **Analyze your specific markets** with custom queries
4. **Make data-driven decisions** on advertising budget

## Support

- Questions? Check the main [README.md](README.md)
- SerpAPI docs: https://serpapi.com/google-trends-api
- Issues: Create a GitHub issue

---

**Ready to make data-driven marketing decisions!** 🚀
