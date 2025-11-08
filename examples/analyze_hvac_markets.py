"""
Example: Analyze HVAC Service Markets in Huntsville, AL and St. Louis, MO

This script demonstrates how to use the SerpAPI client directly to analyze
which HVAC services to advertise in specific markets for winter.
"""
import asyncio
import json
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from serpapi_trends_mcp.client import SerpAPIClient
from dotenv import load_dotenv


async def analyze_hvac_markets():
    """
    Analyze HVAC service demand in Huntsville, AL and St. Louis, MO
    to determine winter advertising strategy.
    """
    # Load API key
    load_dotenv()
    api_key = os.getenv("SERPAPI_KEY")

    if not api_key:
        print("Error: SERPAPI_KEY not found in .env file")
        return

    client = SerpAPIClient(api_key)

    try:
        print("=" * 80)
        print("HVAC Service Market Analysis")
        print("Locations: Huntsville, AL & St. Louis, MO")
        print("Period: Past 3 months (going into winter)")
        print("=" * 80)
        print()

        # Define services to analyze
        services = [
            "hvac repair",
            "furnace repair",
            "heat pump repair",
        ]

        # Analyze Alabama (Huntsville area)
        print("\n📍 ALABAMA ANALYSIS")
        print("-" * 80)

        # Get data for primary service (HVAC repair)
        alabama_results = await client.get_interest_by_region(
            query="hvac repair",
            date="today 3-m",
            resolution="CITY",
            geo="US-AL"
        )

        print("\nTop 10 Cities in Alabama by 'HVAC Repair' Interest:")
        interest_data = alabama_results.get("interest_by_region", [])
        interest_data.sort(key=lambda x: x.get("extracted_value", 0), reverse=True)

        for i, item in enumerate(interest_data[:10], 1):
            location = item.get("location", "Unknown")
            value = item.get("extracted_value", 0)
            print(f"  {i}. {location}: {value}/100")

        # Analyze Missouri (St. Louis area)
        print("\n\n📍 MISSOURI ANALYSIS")
        print("-" * 80)

        missouri_results = await client.get_interest_by_region(
            query="hvac repair",
            date="today 3-m",
            resolution="CITY",
            geo="US-MO"
        )

        print("\nTop 10 Cities in Missouri by 'HVAC Repair' Interest:")
        interest_data = missouri_results.get("interest_by_region", [])
        interest_data.sort(key=lambda x: x.get("extracted_value", 0), reverse=True)

        for i, item in enumerate(interest_data[:10], 1):
            location = item.get("location", "Unknown")
            value = item.get("extracted_value", 0)
            print(f"  {i}. {location}: {value}/100")

        # Compare heating vs cooling over time in Alabama
        print("\n\n📈 SEASONAL TRENDS - ALABAMA")
        print("-" * 80)

        alabama_timeline = await client.get_interest_over_time(
            query="furnace repair,heating repair,ac repair",
            date="today 12-m",
            geo="US-AL"
        )

        timeline_data = alabama_timeline.get("interest_over_time", {}).get("timeline_data", [])

        if timeline_data:
            # Show recent 5 data points
            print("\nRecent Search Interest Trends (last 5 periods):")
            for item in timeline_data[-5:]:
                date = item.get("date", "")
                values = item.get("values", [])
                print(f"\n  {date}:")
                for val in values:
                    query_term = val.get("query", "")
                    value = val.get("value", 0)
                    # Convert to int if string
                    if isinstance(value, str):
                        try:
                            value = int(value)
                        except ValueError:
                            value = 0
                    # Simple bar chart
                    bar = "█" * (value // 2)
                    print(f"    {query_term:20} {value:3}/100 {bar}")

        # Compare heating vs cooling over time in Missouri
        print("\n\n📈 SEASONAL TRENDS - MISSOURI")
        print("-" * 80)

        missouri_timeline = await client.get_interest_over_time(
            query="furnace repair,heating repair,ac repair",
            date="today 12-m",
            geo="US-MO"
        )

        timeline_data = missouri_timeline.get("interest_over_time", {}).get("timeline_data", [])

        if timeline_data:
            # Show recent 5 data points
            print("\nRecent Search Interest Trends (last 5 periods):")
            for item in timeline_data[-5:]:
                date = item.get("date", "")
                values = item.get("values", [])
                print(f"\n  {date}:")
                for val in values:
                    query_term = val.get("query", "")
                    value = val.get("value", 0)
                    # Convert to int if string
                    if isinstance(value, str):
                        try:
                            value = int(value)
                        except ValueError:
                            value = 0
                    # Simple bar chart
                    bar = "█" * (value // 2)
                    print(f"    {query_term:20} {value:3}/100 {bar}")

        # Get related queries for Alabama
        print("\n\n🔍 RELATED SEARCH QUERIES - ALABAMA")
        print("-" * 80)

        related_al = await client.get_related_queries(
            query="furnace repair",
            date="today 3-m",
            geo="US-AL"
        )

        related_queries = related_al.get("related_queries", {})
        top_queries = related_queries.get("top", [])
        rising_queries = related_queries.get("rising", [])

        if top_queries:
            print("\nTop Related Queries:")
            for i, query_item in enumerate(top_queries[:5], 1):
                query_text = query_item.get("query", "")
                value = query_item.get("value", 0)
                print(f"  {i}. {query_text} ({value}/100)")

        if rising_queries:
            print("\nRising Queries (fastest growing):")
            for i, query_item in enumerate(rising_queries[:5], 1):
                query_text = query_item.get("query", "")
                value = query_item.get("value", "")
                print(f"  {i}. {query_text} ({value})")

        # Recommendations
        print("\n\n💡 RECOMMENDATIONS")
        print("=" * 80)
        print("""
Based on the Google Trends data:

1. GEOGRAPHIC TARGETING:
   - Focus on top 3-5 cities in each state with highest interest scores
   - Allocate budget proportionally to interest scores

2. SERVICE FOCUS:
   - Compare heating (furnace/heating repair) vs cooling (AC) trends
   - Winter: Prioritize heating services if they show higher interest
   - Monitor seasonal shifts - heating demand typically peaks Nov-Feb

3. KEYWORD STRATEGY:
   - Include related queries in your ad campaigns
   - Pay attention to "rising" queries - these are emerging opportunities
   - Consider long-tail keywords from related searches

4. TIMING:
   - Launch heating service campaigns before interest peaks
   - Monitor weekly trends to adjust budget allocation
   - Be ready to pivot budget if unseasonably warm/cold weather

5. NEXT STEPS:
   - Set up Google Ads campaigns targeting identified cities
   - Use related queries as additional keywords
   - Monitor actual conversion data against search interest
   - Re-run this analysis monthly to adjust strategy
        """)

    except Exception as e:
        print(f"\n❌ Error: {str(e)}")

    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(analyze_hvac_markets())
