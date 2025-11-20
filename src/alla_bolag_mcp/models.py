"""Data models for Alla Bolag MCP server."""

from dataclasses import dataclass
from typing import Optional, List


@dataclass
class CompanySearchResult:
    """Company information from search results."""
    name: str
    org_number: str
    location: str
    link: str
    revenue: Optional[str] = None
    employees: Optional[str] = None


@dataclass
class CompanyInfo:
    """Detailed company information."""
    name: str
    org_number: str
    location: str
    status: str
    revenue: Optional[str] = None
    employees: Optional[str] = None
    phone: Optional[str] = None
    industries: Optional[List[str]] = None
    description: Optional[str] = None

