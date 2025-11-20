"""FastMCP server implementation for Alla Bolag."""

import logging
import os
from typing import List, Optional, Literal

from fastmcp import FastMCP

from alla_bolag_mcp import scraper
from alla_bolag_mcp.models import CompanySearchResult, CompanyInfo
from alla_bolag_mcp.swedish_regions import (
    ALL_REGIONS,
    get_municipalities_for_region,
    get_region_for_municipality
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastMCP server instance
mcp = FastMCP("alla_bolag")


@mcp.tool()
def list_industries() -> List[str]:
    """
    Get all available industries (branscher) from Alla Bolag.
    
    **IMPORTANT**: Use this tool first before using `search_companies_filtered`.
    Industry names must match exactly (case-sensitive) for filtered searches.
    
    Returns:
        List of all industry names that can be used for filtered searches.
        Example: ["Advokatbyråer", "Affärsinformation", "Affärssystem", ...]
    """
    try:
        logger.info("Listing industries")
        industries = scraper.list_industries()
        return industries
    except Exception as e:
        logger.error(f"Error listing industries: {e}")
        raise


@mcp.tool()
def list_regions() -> List[str]:
    """
    Get all Swedish regions (län/counties).
    
    Returns:
        List of all Swedish regions. Use these with `search_companies_filtered`
        or `list_municipalities_for_region`.
        Example: ["Stockholm", "Västra Götaland", "Skåne", ...]
    """
    try:
        logger.info("Listing regions")
        return ALL_REGIONS
    except Exception as e:
        logger.error(f"Error listing regions: {e}")
        raise


@mcp.tool()
def list_municipalities_for_region(region: str) -> List[str]:
    """
    Get all municipalities (kommuner) for a specific region.
    
    Use this to find municipalities within a region for more targeted searches.
    Municipality names can be used with `search_companies_filtered`.
    
    Args:
        region: Region name (län). Use `list_regions` to get valid region names.
        
    Returns:
        List of municipalities in the specified region.
        Example: For "Stockholm" returns ["Stockholm", "Huddinge", "Solna", ...]
    """
    try:
        logger.info(f"Listing municipalities for region: {region}")
        municipalities = get_municipalities_for_region(region)
        if not municipalities:
            raise ValueError(f"Region '{region}' not found. Use `list_regions` to get valid region names.")
        return municipalities
    except Exception as e:
        logger.error(f"Error listing municipalities: {e}")
        raise


@mcp.tool()
def search_companies_by_name(name: str) -> List[dict]:
    """
    Search for companies by name.
    
    Args:
        name: Company name to search for
        
    Returns:
        List of companies matching the name, each with:
        - name: Company name
        - org_number: Organization number (XXXXXX-XXXX)
        - location: Company location
        - link: Path to company page
        - revenue: Revenue (optional)
        - employees: Number of employees (optional)
    """
    try:
        logger.info(f"Searching companies by name: {name}")
        results = scraper.search_companies_by_name(name)
        return [
            {
                "name": r.name,
                "org_number": r.org_number,
                "location": r.location,
                "link": r.link,
                "revenue": r.revenue,
                "employees": r.employees,
            }
            for r in results
        ]
    except Exception as e:
        logger.error(f"Error searching companies by name: {e}")
        raise


@mcp.tool()
def search_companies_filtered(
    industry: str,
    location: Optional[str] = None,
    municipality: Optional[str] = None,
    max_results: int = 100,
    sort_by: Optional[Literal["relevance", "revenue_asc", "revenue_desc", "employees_asc", "employees_desc"]] = "relevance"
) -> List[dict]:
    """
    Search for companies by industry with optional location and municipality filters.
    
    **REQUIRED**: Industry must be provided. Use `list_industries` first to get valid industry names.
    
    **Pagination**: Automatically handles pagination up to max_results (default: 100).
    This prevents rate limiting issues when dealing with large result sets.
    
    **Sorting**: Results can be sorted by revenue, employees, or relevance (default).
    
    Args:
        industry: Industry name (REQUIRED - must match exactly from list_industries)
        location: Optional county/län name (e.g., "Stockholm", "Västra Götaland")
                 Use `list_regions` to get valid region names.
        municipality: Optional municipality/kommun name (requires location to be set)
                     Use `list_municipalities_for_region` to get valid municipality names.
        max_results: Maximum number of results to return (default: 100, max recommended: 100)
        sort_by: Sort order:
            - "relevance" (default): Sort by relevance
            - "revenue_asc": Revenue ascending (smallest companies first)
            - "revenue_desc": Revenue descending (largest companies first)
            - "employees_asc": Employees ascending (fewest employees first)
            - "employees_desc": Employees descending (most employees first)
        
    Returns:
        List of companies in the specified industry (up to max_results), each with:
        - name: Company name
        - org_number: Organization number (XXXXXX-XXXX)
        - location: Company location
        - link: Path to company page
        - revenue: Revenue (optional - may be missing for some companies)
        - employees: Number of employees (optional - may be missing for some companies)
        
    **Note**: Some companies may not have revenue or employee data available.
    This is normal and indicates the information is not publicly available for that company.
    """
    try:
        logger.info(
            f"Searching companies filtered (industry: {industry}, location: {location}, "
            f"municipality: {municipality}, max_results: {max_results}, sort_by: {sort_by})"
        )
        
        # Validate municipality requires location
        if municipality and not location:
            raise ValueError("municipality requires location to be set. Set location first.")
        
        results = scraper.search_companies_filtered(
            industry=industry,
            location=location,
            municipality=municipality,
            max_results=max_results,
            sort_by=sort_by
        )
        
        return [
            {
                "name": r.name,
                "org_number": r.org_number,
                "location": r.location,
                "link": r.link,
                "revenue": r.revenue,
                "employees": r.employees,
            }
            for r in results
        ]
    except Exception as e:
        logger.error(f"Error searching companies filtered: {e}")
        raise


@mcp.tool()
def get_company_info(link: str) -> dict:
    """
    Get detailed information for a specific company.
    
    Args:
        link: Company page path from search results (e.g., "/foretag/company-name/...")
        
    Returns:
        Detailed company information including:
        - name: Company name
        - org_number: Organization number (XXXXXX-XXXX)
        - location: Company location
        - status: Company status
        - revenue: Revenue (optional)
        - employees: Number of employees (optional)
        - phone: Phone number (optional)
        - industries: List of industries (optional)
        - description: Company description (optional)
    """
    try:
        logger.info(f"Getting company info for: {link}")
        info = scraper.get_company_info(link)
        return {
            "name": info.name,
            "org_number": info.org_number,
            "location": info.location,
            "status": info.status,
            "revenue": info.revenue,
            "employees": info.employees,
            "phone": info.phone,
            "industries": info.industries,
            "description": info.description,
        }
    except Exception as e:
        logger.error(f"Error getting company info: {e}")
        raise


def main():
    """Main entry point for the MCP server."""
    # Get configuration from environment variables
    host = os.getenv("FASTMCP_HOST", "0.0.0.0")
    port = int(os.getenv("FASTMCP_PORT", "8003"))
    path = os.getenv("FASTMCP_PATH", "/sse")
    
    logger.info(f"Starting Alla Bolag MCP server on {host}:{port}{path}")
    
    # Run server with SSE transport
    mcp.run(transport="sse", host=host, port=port, path=path)


if __name__ == "__main__":
    main()

