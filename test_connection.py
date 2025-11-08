"""Quick test to verify SerpAPI connection and data structure"""
import asyncio
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from serpapi_trends_mcp.client import SerpAPIClient
from dotenv import load_dotenv

async def test_connection():
    load_dotenv()
    api_key = os.getenv("SERPAPI_KEY")

    if not api_key:
        print("❌ Error: SERPAPI_KEY not found")
        return

    client = SerpAPIClient(api_key)

    try:
        print("🧪 Testing SerpAPI Connection...")
        print("=" * 80)

        # Test 1: Interest by region
        print("\n📍 Test 1: Interest by Region (Alabama - CITY level)")
        print("-" * 80)
        result = await client.get_interest_by_region(
            query="hvac repair",
            date="today 3-m",
            resolution="CITY",
            geo="US-AL"
        )

        print(f"✅ Status: Success")
        print(f"Keys in response: {list(result.keys())}")

        if "interest_by_region" in result:
            regions = result["interest_by_region"]
            print(f"Number of regions: {len(regions)}")
            if regions:
                print(f"\nFirst region data structure:")
                print(json.dumps(regions[0], indent=2))
                print(f"\nTop 5 regions:")
                for i, region in enumerate(regions[:5], 1):
                    print(f"  {i}. {region}")
        else:
            print("⚠️  No 'interest_by_region' key found")
            print("Full response:")
            print(json.dumps(result, indent=2)[:500])

        # Test 2: Interest over time
        print("\n\n📈 Test 2: Interest Over Time (Missouri)")
        print("-" * 80)
        result2 = await client.get_interest_over_time(
            query="furnace repair",
            date="now 7-d",
            geo="US-MO"
        )

        print(f"✅ Status: Success")
        print(f"Keys in response: {list(result2.keys())}")

        if "interest_over_time" in result2:
            timeline = result2["interest_over_time"].get("timeline_data", [])
            print(f"Number of data points: {len(timeline)}")
            if timeline:
                print(f"\nFirst data point:")
                print(json.dumps(timeline[0], indent=2))

        print("\n" + "=" * 80)
        print("✅ All tests passed! SerpAPI connection working correctly.")

    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(test_connection())
