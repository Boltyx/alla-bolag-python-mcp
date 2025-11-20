# Alla Bolag MCP Server - Features & Usage Guide

## Overview

This MCP server provides access to Swedish company data from Alla Bolag (Swedish company registry).

## Search Modes

### 1. Name Search
Use `search_companies_by_name` to search by company name.
- Simple text search
- Returns matching companies

### 2. Filtered Search (Industry-based)
Use `search_companies_filtered` for industry-based searches with optional location/municipality filters.

**Requirements:**
- **Industry is REQUIRED** - Use `list_industries` first to get exact industry names
- Location (county/län) is optional
- Municipality is optional (requires location to be set)
- Results limited to 100 by default (configurable via `max_results`)
- Supports sorting by revenue, employees, or relevance

## Available Tools

### `list_industries`
Get all available industries (branscher) from Alla Bolag.
- **IMPORTANT**: Use this first before filtered searches
- Industry names must match exactly (case-sensitive)

### `list_regions`
Get all Swedish regions (län/counties).
- Use with `search_companies_filtered` or `list_municipalities_for_region`

### `list_municipalities_for_region`
Get all municipalities (kommuner) for a specific region.
- Use to find municipalities within a region for targeted searches
- Requires valid region name (use `list_regions`)

### `search_companies_by_name`
Search companies by name.
- Simple name-based search

### `search_companies_filtered`
Advanced search with industry and optional location/municipality filters.

**Parameters:**
- `industry` (required): Industry name from `list_industries`
- `location` (optional): County/län name
- `municipality` (optional): Municipality name (requires location)
- `max_results` (default: 100): Maximum results to return
- `sort_by` (default: "relevance"): Sort order:
    - "relevance": Sort by relevance (default)
    - "revenue_asc": Revenue ascending (smallest companies first)
    - "revenue_desc": Revenue descending (largest companies first)
    - "employees_asc": Employees ascending (fewest employees first)
    - "employees_desc": Employees descending (most employees first)

**Pagination:**
- Automatically handles pagination up to `max_results`
- Fetches multiple pages as needed
- Includes rate limiting delays (0.5s between pages)

### `get_company_info`
Get detailed information for a specific company.
- Requires company link from search results

## Important Notes

### Missing Data
- Some company information may be missing (revenue, employees, etc.)
- This is normal and indicates the information is not publicly available
- Not all companies have complete data

### Rate Limiting
- Server implements delays between requests (0.5s between pages)
- Default max_results is 100 to avoid rate limiting
- For large searches, use municipality filter to narrow results

### Best Practices
1. Always use `list_industries` first to get exact industry names
2. Use `list_regions` and `list_municipalities_for_region` to narrow searches
3. Use municipality filter when possible to reduce result sets
4. Use sorting (revenue/employees) to get top companies
5. Keep max_results reasonable (default 100 is recommended)

## Example Workflow

1. Get industries: `list_industries()` → ["Advokatbyråer", ...]
2. Get regions: `list_regions()` → ["Stockholm", "Västra Götaland", ...]
3. Get municipalities: `list_municipalities_for_region("Stockholm")` → ["Stockholm", "Huddinge", ...]
4. Search: `search_companies_filtered("Advokatbyråer", location="Stockholm", municipality="Stockholm", max_results=50, sort_by="revenue_desc")` (for largest companies)

