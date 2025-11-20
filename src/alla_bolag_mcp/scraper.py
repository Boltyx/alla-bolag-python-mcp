"""Web scraping logic for Alla Bolag."""

import logging
import re
import time
from typing import List, Optional, Literal
from urllib.parse import quote

import requests
from bs4 import BeautifulSoup

from alla_bolag_mcp.models import CompanySearchResult, CompanyInfo

logger = logging.getLogger(__name__)

BASE_URL = "https://www.allabolag.se"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Connection': 'keep-alive',
}


def _get_page(url: str, delay: float = 0.3) -> BeautifulSoup:
    """
    Fetch and parse a webpage with optional rate limiting delay.
    
    Args:
        url: URL to fetch
        delay: Delay in seconds before making the request (default: 0.3s)
    """
    try:
        if delay > 0:
            time.sleep(delay)
        logger.debug(f"Fetching URL: {url}")
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return BeautifulSoup(response.content, 'lxml')
    except requests.RequestException as e:
        logger.error(f"Error fetching {url}: {e}")
        raise


def list_industries() -> List[str]:
    """
    Get all available industries from Alla Bolag.
    
    Returns:
        List of industry names
    """
    try:
        url = f"{BASE_URL}/branscher"
        soup = _get_page(url)
        
        industries = []
        # Find all industry links
        # URLs may be encoded (bransch-s%C3%B6k) or decoded (bransch-sök)
        for link in soup.find_all('a'):
            href = link.get('href', '')
            if href and ('bransch-sök' in href or 'bransch-s%C3%B6k' in href or '/bransch-s' in href):
                # Only include links that have a query parameter (actual industry links)
                if '?q=' in href:
                    industry_name = link.get_text(strip=True)
                    if industry_name and industry_name not in industries:
                        industries.append(industry_name)
        
        logger.info(f"Found {len(industries)} industries")
        return sorted(industries)
    except Exception as e:
        logger.error(f"Error listing industries: {e}")
        raise


def search_companies_by_name(name: str) -> List[CompanySearchResult]:
    """
    Search companies by name.
    
    Args:
        name: Company name to search for
        
    Returns:
        List of company search results
    """
    try:
        query = quote(name)
        url = f"{BASE_URL}/bransch-sök?q={query}"
        return _parse_search_results(url)
    except Exception as e:
        logger.error(f"Error searching companies by name '{name}': {e}")
        raise


def search_companies_filtered(
    industry: str,
    location: Optional[str] = None,
    municipality: Optional[str] = None,
    max_results: int = 100,
    sort_by: Optional[Literal["relevance", "revenue_asc", "revenue_desc", "employees_asc", "employees_desc"]] = "relevance"
) -> List[CompanySearchResult]:
    """
    Search companies by industry with optional location and municipality filters.
    Supports pagination to retrieve multiple pages up to max_results.
    
    Args:
        industry: Industry name (must match exactly from list_industries)
        location: Optional county/län name (e.g., "Stockholm", "Västra Götaland")
        municipality: Optional municipality/kommun name (requires location to be set)
        max_results: Maximum number of results to return (default: 100)
        sort_by: Sort order:
            - "relevance" (default): Sort by relevance
            - "revenue_asc": Revenue ascending (smallest first)
            - "revenue_desc": Revenue descending (largest first)
            - "employees_asc": Employees ascending (fewest first)
            - "employees_desc": Employees descending (most first)
        
    Returns:
        List of company search results (up to max_results)
    """
    try:
        query = quote(industry)
        url = f"{BASE_URL}/bransch-sök?q={query}"
        
        # Add location filter if provided
        if location:
            location_encoded = quote(location)
            url = f"{url}&län={location_encoded}"
        
        # Add municipality filter if provided
        if municipality:
            municipality_encoded = quote(municipality)
            url = f"{url}&kommun={municipality_encoded}"
        
        # Add sorting parameter
        # Based on Alla Bolag URL parameters:
        # - relevance: no parameter (default)
        # - revenue: omsattning_asc (ascending) or omsattning_desc (descending)
        # - employees: anstallda_asc (ascending) or anstallda_desc (descending)
        if sort_by == "revenue_asc":
            url = f"{url}&sort=omsattning_asc"
        elif sort_by == "revenue_desc":
            url = f"{url}&sort=omsattning_desc"
        elif sort_by == "employees_asc":
            url = f"{url}&sort=anstallda_asc"
        elif sort_by == "employees_desc":
            url = f"{url}&sort=anstallda_desc"
        # "relevance" is default, no parameter needed
        
        # Fetch results with pagination
        all_results = []
        page = 1
        results_per_page = 25  # Typical results per page on Alla Bolag
        
        while len(all_results) < max_results:
            page_url = f"{url}&sida={page}" if page > 1 else url
            logger.debug(f"Fetching page {page}: {page_url}")
            
            page_results = _parse_search_results(page_url)
            
            if not page_results:
                # No more results
                break
            
            # Add results up to max_results
            remaining = max_results - len(all_results)
            all_results.extend(page_results[:remaining])
            
            # If we got fewer results than expected, we're probably on the last page
            if len(page_results) < results_per_page:
                break
            
            # If we've reached max_results, stop
            if len(all_results) >= max_results:
                break
            
            # Rate limiting: delay between page requests
            time.sleep(0.5)  # 500ms delay to avoid rate limiting
            page += 1
        
        logger.info(f"Retrieved {len(all_results)} results (requested max: {max_results})")
        return all_results[:max_results]
    except Exception as e:
        logger.error(f"Error searching companies filtered (industry: {industry}, location: {location}): {e}")
        raise


def _parse_search_results(url: str) -> List[CompanySearchResult]:
    """Parse search results page and extract company information."""
    try:
        soup = _get_page(url)
        results = []
        
        # Try card patterns (matching TypeScript implementation)
        # Primary: .MuiGrid-root.SearchResultCard-card
        cards = soup.find_all('div', class_=lambda x: x and 'SearchResultCard-card' in str(x) and 'MuiGrid-root' in str(x) if x else False)
        
        if not cards:
            # Fallback: SimpleSearchResultCard-card (newer format from browser)
            cards = soup.find_all('div', class_=lambda x: x and 'SimpleSearchResultCard-card' in str(x) if x else False)
        
        if not cards:
            # Last resort: any card with SearchResultCard
            cards = soup.find_all('div', class_=lambda x: x and 'SearchResultCard-card' in str(x) if x else False)
        
        logger.debug(f"Found {len(cards)} company cards")
        
        for card in cards:
            try:
                # Extract company name and link
                # Try h2.MuiTypography-h2 first (from browser investigation)
                name_elem = card.find('h2', class_=lambda x: x and ('Typography-h2' in str(x) or 'Typography-h3' in str(x)) if x else False)
                if not name_elem:
                    # Fallback to any h2
                    name_elem = card.find('h2')
                
                if name_elem:
                    link_elem = name_elem.find('a')
                    if link_elem:
                        name = link_elem.get_text(strip=True)
                        link = link_elem.get('href', '')
                    else:
                        name = name_elem.get_text(strip=True)
                        link = ''
                else:
                    continue
                
                # Extract organization number (matching TypeScript: .CardHeader-propertyList containing "Org.nr")
                org_number = ''
                property_lists = card.find_all(class_=lambda x: x and 'CardHeader-propertyList' in str(x) if x else False)
                for prop_list in property_lists:
                    if 'Org.nr' in prop_list.get_text():
                        org_text = prop_list.get_text(strip=True)
                        # Extract org number (format: XXXXXX-XXXX)
                        org_match = re.search(r'(\d{6}-\d{4})', org_text)
                        if org_match:
                            org_number = org_match.group(1)
                            break
                
                # Extract location
                location = ''
                location_elem = card.find(class_=lambda x: x and 'fa-location-dot' in str(x) if x else False)
                if location_elem:
                    location_parent = location_elem.parent
                    location = location_parent.get_text(strip=True)
                
                # Extract revenue (matching TypeScript: .CardHeader-propertyBlock containing "Omsättning")
                revenue = None
                property_blocks = card.find_all(class_=lambda x: x and 'CardHeader-propertyBlock' in str(x) if x else False)
                for prop_block in property_blocks:
                    prop_text = prop_block.get_text(strip=True)
                    if 'Omsättning' in prop_text:
                        revenue = prop_text.replace('Omsättning', '').strip()
                        # Remove year if present (4 digits)
                        revenue = re.sub(r'\d{4}', '', revenue).strip()
                        break
                
                # Extract employees (matching TypeScript: .CardHeader-propertyBlock containing "Anställda")
                employees = None
                for prop_block in property_blocks:
                    prop_text = prop_block.get_text(strip=True)
                    if 'Anställda' in prop_text:
                        employees = prop_text.replace('Anställda', '').strip()
                        break
                
                if name and org_number:
                    results.append(CompanySearchResult(
                        name=name,
                        org_number=org_number,
                        location=location,
                        link=link,
                        revenue=revenue if revenue else None,
                        employees=employees if employees else None
                    ))
                    logger.debug(f"Parsed company: {name} ({org_number})")
            except Exception as e:
                logger.warning(f"Error parsing company card: {e}")
                continue
        
        logger.info(f"Parsed {len(results)} companies from search results")
        return results
    except Exception as e:
        logger.error(f"Error parsing search results: {e}")
        raise


def get_company_info(link: str) -> CompanyInfo:
    """
    Get detailed information for a specific company.
    
    Args:
        link: Company page path (e.g., "/foretag/company-name/...")
        
    Returns:
        Detailed company information
    """
    try:
        url = f"{BASE_URL}{link}"
        soup = _get_page(url)
        
        # Extract name and org number from title
        title = soup.find('title')
        if not title:
            raise ValueError("Could not find title tag")
        
        title_text = title.get_text(strip=True)
        # Format can be: "Name - XXXXXX-XXXX" or "Name - Org.nr XXXXXX-XXXX - ..."
        # Try both patterns
        title_match = re.match(r'^(.+?)\s*-\s*(?:Org\.nr\s+)?(\d{6}-\d{4})', title_text)
        if not title_match:
            raise ValueError(f"Could not parse company name and org number from title: {title_text}")
        
        name = title_match.group(1).strip()
        org_number = title_match.group(2)
        
        # Extract location
        location = ''
        location_elem = soup.find(class_=lambda x: x and 'fa-location-dot' in str(x) if x else False)
        if location_elem:
            location_parent = location_elem.parent
            location = location_parent.get_text(strip=True)
        
        # Extract phone
        phone = None
        phone_elem = soup.find(class_=lambda x: x and 'fa-phone-flip' in str(x) if x else False)
        if phone_elem:
            phone_parent = phone_elem.parent
            phone_text = phone_parent.get_text(strip=True)
            phone = phone_text.replace('Telefon', '').strip()
        
        # Extract revenue and employees from metrics
        revenue = None
        employees = None
        metrics = soup.find_all(class_=lambda x: x and 'CardHeader-propertyBlock' in str(x) if x else False)
        for metric in metrics:
            metric_text = metric.get_text(strip=True)
            if 'Omsättning' in metric_text:
                revenue = metric_text.replace('Omsättning', '').strip()
                # Remove year if present
                revenue = re.sub(r'\d{4}', '', revenue).strip()
            elif 'Anställda' in metric_text:
                employees = metric_text.replace('Anställda', '').strip()
        
        # Extract industries
        industries = []
        industry_tags = soup.find_all(class_=lambda x: x and 'Tag-root' in str(x) if x else False)
        for tag in industry_tags:
            tag_link = tag.find('a')
            if tag_link:
                industry_name = tag_link.get_text(strip=True)
                if industry_name:
                    industries.append(industry_name)
        
        # Extract description
        description = None
        desc_elem = soup.find(class_=lambda x: x and 'company-description' in str(x) if x else False)
        if desc_elem:
            description = desc_elem.get_text(strip=True)
        
        return CompanyInfo(
            name=name,
            org_number=org_number,
            location=location,
            status='Active',  # Default since we can access the page
            revenue=revenue if revenue else None,
            employees=employees if employees else None,
            phone=phone if phone else None,
            industries=industries if industries else None,
            description=description if description else None
        )
    except Exception as e:
        logger.error(f"Error getting company info for {link}: {e}")
        raise

