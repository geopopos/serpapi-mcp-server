"""
SerpAPI Client for Google Trends
Handles API interactions with SerpAPI's Google Trends endpoints
"""
import httpx
from typing import Optional, Dict, Any, List


class SerpAPIClient:
    """Async client for SerpAPI Google Trends endpoints"""

    BASE_URL = "https://serpapi.com/search"

    def __init__(self, api_key: str):
        """
        Initialize SerpAPI client.

        Args:
            api_key: SerpAPI API key (get from https://serpapi.com/manage-api-key)
        """
        self.api_key = api_key
        self.client = httpx.AsyncClient(timeout=30.0)

    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()

    async def _make_request(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make a request to SerpAPI.

        Args:
            params: Query parameters for the request

        Returns:
            API response as dictionary

        Raises:
            httpx.HTTPStatusError: If request fails
        """
        # Add API key to all requests
        params["api_key"] = self.api_key

        response = await self.client.get(self.BASE_URL, params=params)
        response.raise_for_status()

        data = response.json()

        # Check for SerpAPI error
        if "error" in data:
            raise ValueError(f"SerpAPI Error: {data['error']}")

        return data

    async def get_interest_by_region(
        self,
        query: str,
        date: str = "now 7-d",
        resolution: str = "REGION",
        geo: str = "US",
        cat: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Get Google Trends interest by region data.

        This shows which regions show the most interest in a search term.

        Args:
            query: Search term to analyze (single term only - API limitation)
            date: Time range for trends. Options:
                - "now 1-H" (past hour)
                - "now 4-H" (past 4 hours)
                - "now 1-d" (past day)
                - "now 7-d" (past 7 days, default)
                - "today 1-m" (past 30 days)
                - "today 3-m" (past 90 days)
                - "today 12-m" (past 12 months)
                - "today 5-y" (past 5 years)
                - "all" (since 2004)
                - "YYYY-MM-DD YYYY-MM-DD" (custom range)
            resolution: Geographic resolution. Options:
                - "COUNTRY" - Country level
                - "REGION" - State/region level (default)
                - "CITY" - City level
                - "DMA" - Designated Market Area (US only)
            geo: Geographic location code (e.g., "US", "US-AL" for Alabama, "US-MO" for Missouri)
            cat: Optional category code to filter results

        Returns:
            Dictionary containing:
                - interest_by_region: List of regions with interest scores (0-100)
                - search_parameters: Parameters used for the search

        Example:
            # Compare HVAC services interest in Alabama
            client.get_interest_by_region(
                query="hvac repair,furnace repair,ac repair",
                date="today 3-m",
                resolution="CITY",
                geo="US-AL"
            )
        """
        params = {
            "engine": "google_trends",
            "q": query,
            "data_type": "GEO_MAP_0",
            "region": resolution,
            "geo": geo
        }

        if cat is not None:
            params["cat"] = cat

        return await self._make_request(params)

    async def get_interest_over_time(
        self,
        query: str,
        date: str = "now 7-d",
        geo: str = "US",
        cat: Optional[int] = None,
        tz: int = 360
    ) -> Dict[str, Any]:
        """
        Get Google Trends interest over time data.

        This shows how search interest changes over time for given terms.

        Args:
            query: Search term(s) to analyze (can be comma-separated for comparison)
            date: Time range for trends. Options:
                - "now 1-H" (past hour)
                - "now 4-H" (past 4 hours)
                - "now 1-d" (past day)
                - "now 7-d" (past 7 days, default)
                - "today 1-m" (past 30 days)
                - "today 3-m" (past 90 days)
                - "today 12-m" (past 12 months)
                - "today 5-y" (past 5 years)
                - "all" (since 2004)
                - "YYYY-MM-DD YYYY-MM-DD" (custom range)
            geo: Geographic location code (e.g., "US", "US-AL", "US-MO")
            cat: Optional category code to filter results
            tz: Timezone offset in minutes (default: 360 for US Central Time)

        Returns:
            Dictionary containing:
                - interest_over_time: Timeline data with dates and interest values
                - search_parameters: Parameters used for the search

        Example:
            # Compare heating vs cooling interest over winter months
            client.get_interest_over_time(
                query="furnace repair,heating repair,ac repair",
                date="today 3-m",
                geo="US-MO"
            )
        """
        params = {
            "engine": "google_trends",
            "q": query,
            "date": date,
            "data_type": "TIMESERIES",
            "geo": geo,
            "tz": tz
        }

        if cat is not None:
            params["cat"] = cat

        return await self._make_request(params)

    async def get_related_queries(
        self,
        query: str,
        date: str = "now 7-d",
        geo: str = "US",
        cat: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Get related queries for a search term.

        Shows top and rising related queries that people also search for.

        Args:
            query: Search term to analyze
            date: Time range for trends
            geo: Geographic location code
            cat: Optional category code

        Returns:
            Dictionary containing related queries (top and rising)
        """
        params = {
            "engine": "google_trends",
            "q": query,
            "date": date,
            "data_type": "RELATED_QUERIES",
            "geo": geo
        }

        if cat is not None:
            params["cat"] = cat

        return await self._make_request(params)

    async def compare_services_by_region(
        self,
        services: List[str],
        regions: List[str],
        date: str = "today 3-m",
        resolution: str = "CITY"
    ) -> Dict[str, Any]:
        """
        Compare multiple services across multiple regions.

        This is a convenience method to analyze which services are most popular
        in different geographic areas.

        Args:
            services: List of service keywords to compare
            regions: List of region codes (e.g., ["US-AL", "US-MO"])
            date: Time range for analysis
            resolution: Geographic resolution (CITY, REGION, etc.)

        Returns:
            Comparison data for all services across all regions
        """
        results = {}

        for region in regions:
            region_data = await self.get_interest_by_region(
                query=",".join(services),
                date=date,
                resolution=resolution,
                geo=region
            )
            results[region] = region_data

        return {
            "services": services,
            "regions": regions,
            "date_range": date,
            "data": results
        }
