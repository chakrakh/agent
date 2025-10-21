# backend/app/services/real_crawler.py
import aiohttp
import asyncio
from bs4 import BeautifulSoup
import re
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class RealCrawler:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    async def crawl_amazon(self, query: str) -> List[Dict[str, Any]]:
        """Real Amazon crawler - gets actual drone components"""
        try:
            url = f"https://www.amazon.com/s?k={query.replace(' ', '+')}"
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self.headers, timeout=10) as response:
                    if response.status == 200:
                        html = await response.text()
                        return self.parse_amazon(html, query)
        except Exception as e:
            logger.error(f"Amazon crawl error: {e}")
        return []

    def parse_amazon(self, html: str, query: str) -> List[Dict[str, Any]]:
        """Parse real Amazon search results"""
        soup = BeautifulSoup(html, 'html.parser')
        products = []
        
        items = soup.find_all('div', {'data-component-type': 's-search-result'})
        
        for item in items[:5]:  # Limit to 5 results
            try:
                # Extract product data
                title_elem = item.find('h2')
                title = title_elem.text.strip() if title_elem else "Unknown"
                
                price_elem = item.find('span', class_='a-price-whole')
                price = float(price_elem.text.replace(',', '').strip()) if price_elem else 0
                
                link_elem = item.find('a', class_='a-link-normal')
                link = "https://amazon.com" + link_elem['href'] if link_elem else ""
                
                rating_elem = item.find('span', class_='a-icon-alt')
                rating = float(rating_elem.text.split()[0]) if rating_elem else 0
                
                if price > 0 and "drone" in title.lower():
                    products.append({
                        'name': title,
                        'price': price,
                        'rating': rating,
                        'url': link,
                        'source': 'amazon',
                        'type': self.classify_component(title, query)
                    })
            except Exception as e:
                continue
                
        return products

    async def crawl_banggood(self, query: str) -> List[Dict[str, Any]]:
        """Real Banggood crawler"""
        try:
            url = f"https://www.banggood.com/search/{query.replace(' ', '-')}.html"
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self.headers, timeout=10) as response:
                    if response.status == 200:
                        html = await response.text()
                        return self.parse_banggood(html, query)
        except Exception as e:
            logger.error(f"Banggood crawl error: {e}")
        return []

    def parse_banggood(self, html: str, query: str) -> List[Dict[str, Any]]:
        """Parse Banggood results"""
        soup = BeautifulSoup(html, 'html.parser')
        products = []
        
        items = soup.find_all('li', class_='good')
        
        for item in items[:5]:
            try:
                title_elem = item.find('a', class_='title')
                title = title_elem.text.strip() if title_elem else "Unknown"
                
                price_elem = item.find('span', class_='price')
                price_text = price_elem.text if price_elem else ""
                price_match = re.search(r'[\d.]+', price_text)
                price = float(price_match.group()) if price_match else 0
                
                link_elem = item.find('a', class_='title')
                link = link_elem['href'] if link_elem else ""
                if link and not link.startswith('http'):
                    link = "https:" + link
                
                if price > 0:
                    products.append({
                        'name': title,
                        'price': price,
                        'rating': 4.0,  # Default rating
                        'url': link,
                        'source': 'banggood',
                        'type': self.classify_component(title, query)
                    })
            except Exception as e:
                continue
                
        return products

    def classify_component(self, title: str, query: str) -> str:
        """Classify component type based on title and query"""
        title_lower = title.lower()
        
        if any(word in title_lower for word in ['motor', 'kv', 'brushless']):
            return 'motor'
        elif any(word in title_lower for word in ['battery', 'lipo', 'mah']):
            return 'battery'
        elif any(word in title_lower for word in ['propeller', 'prop']):
            return 'propeller'
        elif any(word in title_lower for word in ['camera', 'fpv']):
            return 'camera'
        elif any(word in title_lower for word in ['frame', 'kit']):
            return 'frame'
        elif any(word in title_lower for word in ['controller', 'flight controller']):
            return 'flight_controller'
        else:
            return 'accessory'
