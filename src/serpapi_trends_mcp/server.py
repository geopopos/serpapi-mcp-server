"""
SerpAPI Google Trends MCP Server
FastMCP server exposing Google Trends data via SerpAPI to help analyze regional search interest
"""
import os
import json
import sys
import argparse
from pathlib import Path
from typing import Optional, List
from dotenv import load_dotenv
from fastmcp import FastMCP

# Add parent directory to path for imports when run as script
if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from serpapi_trends_mcp.client import SerpAPIClient
except ImportError:
    from .client import SerpAPIClient

# Parse command line arguments
parser = argparse.ArgumentParser(description='SerpAPI Google Trends MCP Server')
parser.add_argument('--api-key', type=str, help='SerpAPI API key')
args, unknown = parser.parse_known_args()

# Load environment variables from .env file
load_dotenv()

# Initialize MCP server
mcp = FastMCP(
    name="SerpAPI Google Trends",
    instructions="""
    This server provides access to Google Trends data via SerpAPI to help analyze
    search interest patterns by region and over time.

    Core Features:
    - Get search interest by geographic region (country, state/region, city, DMA)
    - Analyze search interest trends over time
    - Compare multiple search terms across different locations
    - Discover related search queries
    - Help make data-driven decisions about regional marketing and advertising

    Use Cases:
    - Identify which services have highest demand in specific cities or regions
    - Compare seasonal trends for different service offerings
    - Understand regional preferences for marketing optimization
    - Research market opportunities in new geographic areas

    All data comes from Google Trends via SerpAPI and represents relative search
    interest (0-100 scale, where 100 = peak popularity).
    """,
    version="0.1.0"
)

# Get API key from command line or environment
api_key = args.api_key or os.getenv("SERPAPI_KEY", "")

# Validate credentials
if not api_key:
    import warnings
    warnings.warn(
        "Missing SERPAPI_KEY. Provide via --api-key argument "
        "or set SERPAPI_KEY environment variable. "
        "Get your API key from: https://serpapi.com/manage-api-key",
        RuntimeWarning
    )
    api_key = "dummy-api-key-for-inspection"

client = SerpAPIClient(api_key=api_key)


# ============================================================================
# MCP TOOLS - Core functionality
# ============================================================================

@mcp.tool
async def get_interest_by_region(
    query: str,
    date: str = "today 3-m",
    resolution: str = "CITY",
    geo: str = "US"
) -> str:
    """
    Get Google Trends interest by region for a search term or comparison of terms.

    Shows which geographic areas have the highest search interest for your terms.
    Perfect for identifying where to focus advertising and marketing efforts.

    Args:
        query: Search term to analyze (single term only due to API limitation)
        date: Time range for analysis. Options:
              - "now 1-H" (past hour)
              - "now 4-H" (past 4 hours)
              - "now 1-d" (past day)
              - "now 7-d" (past 7 days)
              - "today 1-m" (past 30 days)
              - "today 3-m" (past 90 days) - DEFAULT, good for seasonal analysis
              - "today 12-m" (past 12 months)
              - "today 5-y" (past 5 years)
              - "all" (since 2004)
        resolution: Geographic detail level:
                    - "COUNTRY" - Country level
                    - "REGION" - State/region level
                    - "CITY" - City level (DEFAULT - best for local targeting)
                    - "DMA" - Designated Market Area (US media markets)
        geo: Location code. Examples:
             - "US" (entire United States)
             - "US-AL" (Alabama)
             - "US-MO" (Missouri)
             - "US-TN" (Tennessee)

    Returns:
        JSON with regional interest data, ranked by search volume

    Example:
        # Find which cities in Alabama search most for HVAC services
        get_interest_by_region(
            query="hvac repair",
            date="today 3-m",
            resolution="CITY",
            geo="US-AL"
        )
    """
    try:
        result = await client.get_interest_by_region(
            query=query,
            date=date,
            resolution=resolution,
            geo=geo
        )

        # Extract and format the key data
        interest_data = result.get("interest_by_region", [])
        search_params = result.get("search_parameters", {})

        # Sort by value (highest interest first)
        if interest_data:
            interest_data.sort(key=lambda x: x.get("value", 0), reverse=True)

        response = {
            "success": True,
            "query": query,
            "date_range": date,
            "location": geo,
            "resolution": resolution,
            "total_regions": len(interest_data),
            "top_regions": interest_data[:20],  # Top 20 for readability
            "interpretation": {
                "scale": "Values are 0-100, where 100 = highest relative interest",
                "note": "Use these insights to prioritize geographic targeting for ads"
            }
        }

        return json.dumps(response, indent=2)

    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e),
            "message": "Failed to fetch regional interest data"
        }, indent=2)


@mcp.tool
async def get_interest_over_time(
    query: str,
    date: str = "today 3-m",
    geo: str = "US"
) -> str:
    """
    Get Google Trends interest over time to see how search volume changes.

    Shows temporal patterns and seasonality in search behavior. Perfect for
    understanding when demand peaks for services (e.g., heating in winter, AC in summer).

    Args:
        query: Search term(s) to analyze. Use commas to compare multiple terms
               (e.g., "furnace repair,ac repair")
        date: Time range for analysis. Options:
              - "now 1-H" (past hour)
              - "now 4-H" (past 4 hours)
              - "now 1-d" (past day)
              - "now 7-d" (past 7 days)
              - "today 1-m" (past 30 days)
              - "today 3-m" (past 90 days) - DEFAULT
              - "today 12-m" (past 12 months) - Good for seasonal patterns
              - "today 5-y" (past 5 years)
              - "all" (since 2004)
        geo: Location code (e.g., "US", "US-AL", "US-MO")

    Returns:
        JSON with timeline data showing search interest trends

    Example:
        # Compare heating vs cooling service demand in Missouri over winter
        get_interest_over_time(
            query="furnace repair,heating repair,ac repair",
            date="today 12-m",
            geo="US-MO"
        )
    """
    try:
        result = await client.get_interest_over_time(
            query=query,
            date=date,
            geo=geo
        )

        # Extract timeline data
        timeline = result.get("interest_over_time", {}).get("timeline_data", [])
        search_params = result.get("search_parameters", {})

        # Identify peaks and troughs
        if timeline:
            max_point = max(timeline, key=lambda x: sum(v.get("value", 0) for v in x.get("values", [])))
            min_point = min(timeline, key=lambda x: sum(v.get("value", 0) for v in x.get("values", [])))

            response = {
                "success": True,
                "query": query,
                "date_range": date,
                "location": geo,
                "data_points": len(timeline),
                "peak_interest": {
                    "date": max_point.get("date"),
                    "values": max_point.get("values", [])
                },
                "lowest_interest": {
                    "date": min_point.get("date"),
                    "values": min_point.get("values", [])
                },
                "timeline": timeline,
                "interpretation": {
                    "scale": "Values are 0-100, where 100 = peak popularity in this time range",
                    "note": "Use peaks to time your advertising campaigns"
                }
            }
        else:
            response = {
                "success": True,
                "query": query,
                "date_range": date,
                "location": geo,
                "timeline": timeline,
                "message": "No timeline data available for this query"
            }

        return json.dumps(response, indent=2)

    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e),
            "message": "Failed to fetch interest over time data"
        }, indent=2)


@mcp.tool
async def compare_services_in_cities(
    services: str,
    cities: str,
    date: str = "today 3-m"
) -> str:
    """
    Compare multiple services across multiple cities to find the best opportunities.

    This is a specialized tool for service-based businesses to identify which
    services have highest demand in which cities. Perfect for deciding where
    to focus advertising spend.

    Args:
        services: Comma-separated list of service keywords
                  (e.g., "hvac repair,furnace repair,ac repair,heat pump repair")
        cities: Comma-separated list of city/region codes
                (e.g., "US-AL,US-MO" for Alabama and Missouri states, or
                specific city targeting if you know the city codes)
        date: Time range for analysis (default: "today 3-m" for 3 months)

    Returns:
        JSON with comparison data showing which services perform best in each location

    Example:
        # Compare HVAC services in Huntsville, AL area and St. Louis, MO area
        compare_services_in_cities(
            services="hvac repair,furnace repair,ac repair,heat pump repair",
            cities="US-AL,US-MO",
            date="today 3-m"
        )
    """
    try:
        service_list = [s.strip() for s in services.split(",")]
        city_list = [c.strip() for c in cities.split(",")]

        results = {}
        for city in city_list:
            city_data = await client.get_interest_by_region(
                query=services,
                date=date,
                resolution="CITY",
                geo=city
            )
            results[city] = city_data.get("interest_by_region", [])

        # Create summary analysis
        summary = {
            "success": True,
            "services_analyzed": service_list,
            "regions_analyzed": city_list,
            "date_range": date,
            "regional_data": {}
        }

        for region, data in results.items():
            # Sort by interest value
            sorted_data = sorted(data, key=lambda x: x.get("value", 0), reverse=True)
            summary["regional_data"][region] = {
                "top_cities": sorted_data[:10],  # Top 10 cities in this region
                "total_locations": len(sorted_data)
            }

        # Add recommendations
        summary["recommendations"] = {
            "interpretation": "Focus advertising on cities with highest interest values (closer to 100)",
            "next_steps": [
                "Identify top 3-5 cities with highest interest in your target services",
                "Consider seasonal timing - use get_interest_over_time for temporal insights",
                "Budget allocation should correlate with interest scores"
            ]
        }

        return json.dumps(summary, indent=2)

    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e),
            "message": "Failed to compare services across cities"
        }, indent=2)


@mcp.tool
async def get_related_queries(
    query: str,
    date: str = "today 3-m",
    geo: str = "US"
) -> str:
    """
    Discover related search queries to expand your keyword targeting.

    Shows what other terms people search for when interested in your service.
    Useful for finding new keyword opportunities and understanding customer intent.

    Args:
        query: Search term to analyze (single term works best)
        date: Time range for analysis (default: "today 3-m")
        geo: Location code (e.g., "US", "US-AL", "US-MO")

    Returns:
        JSON with top and rising related queries

    Example:
        get_related_queries(
            query="hvac repair",
            date="today 3-m",
            geo="US-AL"
        )
    """
    try:
        result = await client.get_related_queries(
            query=query,
            date=date,
            geo=geo
        )

        related = result.get("related_queries", {})

        response = {
            "success": True,
            "query": query,
            "location": geo,
            "top_queries": related.get("top", []),
            "rising_queries": related.get("rising", []),
            "interpretation": {
                "top": "Most popular related searches",
                "rising": "Queries with biggest growth - emerging opportunities",
                "note": "Use these to expand your keyword targeting"
            }
        }

        return json.dumps(response, indent=2)

    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e),
            "message": "Failed to fetch related queries"
        }, indent=2)


# ============================================================================
# MCP RESOURCES - Reference data
# ============================================================================

@mcp.resource("serpapi://us-states")
async def list_us_states() -> str:
    """
    List US state codes for use in geographic queries.

    Returns state codes that can be used in the 'geo' parameter.
    """
    states = {
        "US-AL": "Alabama",
        "US-AK": "Alaska",
        "US-AZ": "Arizona",
        "US-AR": "Arkansas",
        "US-CA": "California",
        "US-CO": "Colorado",
        "US-CT": "Connecticut",
        "US-DE": "Delaware",
        "US-FL": "Florida",
        "US-GA": "Georgia",
        "US-HI": "Hawaii",
        "US-ID": "Idaho",
        "US-IL": "Illinois",
        "US-IN": "Indiana",
        "US-IA": "Iowa",
        "US-KS": "Kansas",
        "US-KY": "Kentucky",
        "US-LA": "Louisiana",
        "US-ME": "Maine",
        "US-MD": "Maryland",
        "US-MA": "Massachusetts",
        "US-MI": "Michigan",
        "US-MN": "Minnesota",
        "US-MS": "Mississippi",
        "US-MO": "Missouri",
        "US-MT": "Montana",
        "US-NE": "Nebraska",
        "US-NV": "Nevada",
        "US-NH": "New Hampshire",
        "US-NJ": "New Jersey",
        "US-NM": "New Mexico",
        "US-NY": "New York",
        "US-NC": "North Carolina",
        "US-ND": "North Dakota",
        "US-OH": "Ohio",
        "US-OK": "Oklahoma",
        "US-OR": "Oregon",
        "US-PA": "Pennsylvania",
        "US-RI": "Rhode Island",
        "US-SC": "South Carolina",
        "US-SD": "South Dakota",
        "US-TN": "Tennessee",
        "US-TX": "Texas",
        "US-UT": "Utah",
        "US-VT": "Vermont",
        "US-VA": "Virginia",
        "US-WA": "Washington",
        "US-WV": "West Virginia",
        "US-WI": "Wisconsin",
        "US-WY": "Wyoming",
        "US-DC": "District of Columbia"
    }

    return json.dumps({
        "states": states,
        "usage": "Use these codes in the 'geo' parameter (e.g., geo='US-AL' for Alabama)",
        "examples": {
            "Alabama": "US-AL",
            "Missouri": "US-MO",
            "Tennessee": "US-TN"
        }
    }, indent=2)


@mcp.resource("serpapi://time-ranges")
async def list_time_ranges() -> str:
    """
    List available time range options for trend analysis.
    """
    ranges = {
        "past_hour": "now 1-H",
        "past_4_hours": "now 4-H",
        "past_day": "now 1-d",
        "past_week": "now 7-d",
        "past_month": "today 1-m",
        "past_3_months": "today 3-m (recommended for seasonal analysis)",
        "past_year": "today 12-m (recommended for full seasonal patterns)",
        "past_5_years": "today 5-y",
        "all_time": "all (since 2004)"
    }

    return json.dumps({
        "time_ranges": ranges,
        "usage": "Use these in the 'date' parameter",
        "recommendations": {
            "seasonal_analysis": "today 12-m - Shows full year of patterns",
            "recent_trends": "today 3-m - Good for current market conditions",
            "long_term_planning": "today 5-y - Understand multi-year trends"
        }
    }, indent=2)


# ============================================================================
# Server entry point
# ============================================================================

def main():
    """Run the MCP server"""
    # Run with STDIO transport (default for Claude Desktop/Code integration)
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
