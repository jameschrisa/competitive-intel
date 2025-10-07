import requests
from bs4 import BeautifulSoup
import time
import logging
from typing import Dict, Optional, List
from urllib.parse import urljoin, urlparse

class WebScraper:
    def __init__(self, user_agent: str = None):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': user_agent or 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def scrape_website(self, url: str, selectors: Dict[str, str]) -> Dict[str, str]:
        """
        Scrape a website and extract content based on CSS selectors

        Args:
            url: The website URL to scrape
            selectors: Dictionary mapping element names to CSS selectors

        Returns:
            Dictionary with extracted content
        """
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')
            extracted_data = {}

            for element_name, selector in selectors.items():
                content = self._extract_content(soup, selector)
                extracted_data[element_name] = content

            # Extract additional metadata
            extracted_data['page_title'] = self._get_page_title(soup)
            extracted_data['meta_description'] = self._get_meta_description(soup)
            extracted_data['scraped_at'] = time.time()
            extracted_data['url'] = url

            return extracted_data

        except requests.RequestException as e:
            logging.error(f"Error scraping {url}: {e}")
            return {}
        except Exception as e:
            logging.error(f"Unexpected error scraping {url}: {e}")
            return {}

    def _extract_content(self, soup: BeautifulSoup, selector: str) -> str:
        """Extract and clean content from elements matching the selector"""
        elements = soup.select(selector)
        if not elements:
            return ""

        # Get text from all matching elements
        content_parts = []
        for element in elements:
            text = element.get_text(strip=True, separator=' ')
            if text:
                content_parts.append(text)

        return ' | '.join(content_parts) if content_parts else ""

    def _get_page_title(self, soup: BeautifulSoup) -> str:
        """Extract page title"""
        title_element = soup.find('title')
        return title_element.get_text(strip=True) if title_element else ""

    def _get_meta_description(self, soup: BeautifulSoup) -> str:
        """Extract meta description"""
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            return meta_desc.get('content', '').strip()
        return ""

    def batch_scrape(self, competitors: List[Dict]) -> Dict[str, Dict]:
        """
        Scrape multiple competitor websites

        Args:
            competitors: List of competitor configs with 'name', 'url', and 'selectors'

        Returns:
            Dictionary mapping competitor names to their scraped data
        """
        results = {}

        for competitor in competitors:
            name = competitor['name']
            url = competitor['url']
            selectors = competitor['selectors']

            logging.info(f"Scraping {name} at {url}")

            scraped_data = self.scrape_website(url, selectors)
            if scraped_data:
                results[name] = scraped_data
                logging.info(f"Successfully scraped {name}")
            else:
                logging.warning(f"Failed to scrape {name}")

            # Be respectful with rate limiting
            time.sleep(2)

        return results