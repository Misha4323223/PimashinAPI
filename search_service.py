import logging
from duckduckgo_search import DDGS
import time
import requests
import json
from urllib.parse import quote
import random

class SearchService:
    """Service class for handling multiple search providers with fallback"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        # Prioritize Yandex and Russian-friendly providers
        self.search_providers = [
            'yandex_scraper',
            'duckduckgo', 
            'searx_public',
            'bing_scraper'
        ]
        self.current_provider_index = 0
        self.provider_cooldown = {}
        
        # Public SearX instances (проверенные рабочие)
        self.searx_instances = [
            'https://searx.be',
            'https://search.sapti.me', 
            'https://searx.fmac.xyz',
            'https://search.bus-hit.me',
            'https://searx.work'
        ]
        
        # User agents для избежания блокировки
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0'
        ]
    
    def _is_provider_on_cooldown(self, provider):
        """Check if provider is on cooldown"""
        current_time = time.time()
        if provider in self.provider_cooldown:
            cooldown_end = self.provider_cooldown[provider]
            return current_time < cooldown_end
        return False
    
    def _set_provider_cooldown(self, provider, minutes=30):
        """Set provider cooldown for specified minutes"""
        self.provider_cooldown[provider] = time.time() + (minutes * 60)
        self.logger.info(f"Provider {provider} set on cooldown for {minutes} minutes")
    
    def _get_next_provider(self):
        """Get next available provider not on cooldown"""
        for _ in range(len(self.search_providers)):
            provider = self.search_providers[self.current_provider_index]
            self.current_provider_index = (self.current_provider_index + 1) % len(self.search_providers)
            
            if not self._is_provider_on_cooldown(provider):
                return provider
                
        # If all providers on cooldown, use the first one anyway
        return self.search_providers[0]

    def _search_with_duckduckgo(self, query, max_results, region, safesearch):
        """Search using DuckDuckGo"""
        try:
            self.logger.info(f"Trying DuckDuckGo for: {query}")
            
            # Set Russian region by default if worldwide
            if region == 'wt-wt':
                region = 'ru-ru'
            
            with DDGS() as ddgs:
                search_results = list(ddgs.text(
                    keywords=query,
                    region=region,
                    safesearch=safesearch,
                    max_results=max_results,
                    timelimit=None,
                    backend='api'
                ))
            
            formatted_results = []
            for result in search_results:
                formatted_result = {
                    'title': result.get('title', ''),
                    'url': result.get('href', ''),
                    'snippet': result.get('body', ''),
                    'source': 'DuckDuckGo'
                }
                formatted_results.append(formatted_result)
            
            return formatted_results
            
        except Exception as e:
            self.logger.error(f"DuckDuckGo search error: {str(e)}")
            self._set_provider_cooldown('duckduckgo', 15)  # 15 минут таймаут
            return None

    def _search_with_searx(self, query, max_results, region, safesearch):
        """Search using public SearX instances"""
        try:
            # Выбираем случайный SearX instance
            instance = random.choice(self.searx_instances)
            user_agent = random.choice(self.user_agents)
            
            self.logger.info(f"Trying SearX instance: {instance} for: {query}")
            
            headers = {
                'User-Agent': user_agent,
                'Accept': 'application/json',
                'Accept-Language': 'en-US,en;q=0.9,ru;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1'
            }
            
            params = {
                'q': query,
                'format': 'json',
                'categories': 'general',
                'engines': 'google,bing,yandex,startpage',
                'safesearch': '1' if safesearch == 'strict' else '0',
                'time_range': '',
                'language': 'ru-RU'
            }
            
            response = requests.get(
                f"{instance}/search",
                params=params,
                headers=headers,
                timeout=10,
                verify=False  # Some SearX instances have SSL issues
            )
            
            if response.status_code == 200:
                data = response.json()
                results = data.get('results', [])
                
                formatted_results = []
                for result in results[:max_results]:
                    formatted_result = {
                        'title': result.get('title', ''),
                        'url': result.get('url', ''),
                        'snippet': result.get('content', ''),
                        'source': f'SearX ({instance})'
                    }
                    formatted_results.append(formatted_result)
                
                return formatted_results
            else:
                raise Exception(f"HTTP {response.status_code}")
                
        except Exception as e:
            self.logger.error(f"SearX search error: {str(e)}")
            return None

    def _search_with_bing_scraper(self, query, max_results, region, safesearch):
        """Search using Bing web scraping"""
        try:
            user_agent = random.choice(self.user_agents)
            self.logger.info(f"Trying Bing scraper for: {query}")
            
            headers = {
                'User-Agent': user_agent,
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate, br',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1'
            }
            
            # Bing search URL with Russian language
            safe_param = 'strict' if safesearch == 'strict' else 'moderate'
            # Set Russian market and language for better results
            mkt = 'ru-RU' if region in ['ru-ru', 'wt-wt'] else 'en-US'
            url = f"https://www.bing.com/search?q={quote(query)}&count={max_results}&safesearch={safe_param}&mkt={mkt}&setlang=ru"
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                # Простой парсинг HTML для извлечения результатов
                html = response.text
                results = self._parse_bing_results(html, max_results)
                return results
            else:
                raise Exception(f"HTTP {response.status_code}")
                
        except Exception as e:
            self.logger.error(f"Bing scraper error: {str(e)}")
            self._set_provider_cooldown('bing_scraper', 10)
            return None

    def _parse_bing_results(self, html, max_results):
        """Parse Bing HTML results"""
        import re
        
        results = []
        
        # Регулярные выражения для извлечения данных из Bing HTML
        title_pattern = r'<h2[^>]*><a[^>]*href="([^"]*)"[^>]*>([^<]*)</a></h2>'
        snippet_pattern = r'<p class="b_lineclamp[^"]*">([^<]*)</p>'
        
        title_matches = re.findall(title_pattern, html, re.IGNORECASE | re.DOTALL)
        snippet_matches = re.findall(snippet_pattern, html, re.IGNORECASE | re.DOTALL)
        
        for i, (url, title) in enumerate(title_matches[:max_results]):
            snippet = snippet_matches[i] if i < len(snippet_matches) else ""
            
            # Очистка HTML тегов и декодирование
            title = re.sub(r'<[^>]+>', '', title).strip()
            snippet = re.sub(r'<[^>]+>', '', snippet).strip()
            
            if title and url:
                results.append({
                    'title': title,
                    'url': url,
                    'snippet': snippet,
                    'source': 'Bing (scraper)'
                })
        
        return results

    def _search_with_yandex_scraper(self, query, max_results, region, safesearch):
        """Search using Yandex web scraping"""
        try:
            user_agent = random.choice(self.user_agents)
            self.logger.info(f"Trying Yandex scraper for: {query}")
            
            headers = {
                'User-Agent': user_agent,
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'ru-RU,ru;q=0.9,en;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Cookie': 'SRCHHPGUSR=SRCHLANG=ru'
            }
            
            # Yandex search URL - better for Russian content
            safe_param = '1' if safesearch == 'strict' else '0'
            # Use yandex.ru for better Russian results
            url = f"https://yandex.ru/search/?text={quote(query)}&numdoc={max_results}&family={safe_param}&lr=225"
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                html = response.text
                results = self._parse_yandex_results(html, max_results)
                return results
            else:
                raise Exception(f"HTTP {response.status_code}")
                
        except Exception as e:
            self.logger.error(f"Yandex scraper error: {str(e)}")
            self._set_provider_cooldown('yandex_scraper', 5)  # Короткий таймаут для Yandex
            return None

    def _parse_yandex_results(self, html, max_results):
        """Parse Yandex HTML results"""
        import re
        from html import unescape
        
        results = []
        
        # Улучшенные регулярные выражения для Yandex 2025
        patterns = [
            # Основной паттерн
            r'<h2[^>]*class="[^"]*OrganicTitle[^"]*"[^>]*>.*?<a[^>]*href="([^"]*)"[^>]*>([^<]+(?:<[^/][^>]*>[^<]*</[^>]*>[^<]*)*)</a>.*?</h2>.*?<div[^>]*class="[^"]*text[^"]*"[^>]*>([^<]*(?:<[^/][^>]*>[^<]*</[^>]*>[^<]*)*)</div>',
            # Альтернативный паттерн
            r'<div[^>]*class="[^"]*organic[^"]*"[^>]*>.*?<a[^>]*href="([^"]*)"[^>]*>.*?<h2[^>]*>([^<]+(?:<[^/][^>]*>[^<]*</[^>]*>[^<]*)*)</h2>.*?</a>.*?<div[^>]*>([^<]*(?:<[^/][^>]*>[^<]*</[^>]*>[^<]*)*)</div>',
            # Простой паттерн
            r'href="([^"]*)"[^>]*>.*?<.*?>([^<]{10,100})</.*?>.*?<.*?>([^<]{20,200})</.*?>'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, html, re.IGNORECASE | re.DOTALL)
            if matches:
                for i, (url, title, snippet) in enumerate(matches[:max_results]):
                    # Очистка HTML тегов и декодирование
                    title = re.sub(r'<[^>]+>', '', title).strip()
                    snippet = re.sub(r'<[^>]+>', '', snippet).strip()
                    title = unescape(title)
                    snippet = unescape(snippet)
                    
                    if title and url and len(title) > 5 and len(snippet) > 10:
                        # Проверяем, что URL валидный
                        if not url.startswith('http'):
                            continue
                            
                        results.append({
                            'title': title[:200],  # Ограничиваем длину
                            'url': url,
                            'snippet': snippet[:300],
                            'source': 'Yandex'
                        })
                        
                if results:
                    break
        
        return results[:max_results]

    def search(self, query, max_results=10, region='wt-wt', safesearch='moderate'):
        """
        Perform a web search using multiple providers with fallback
        
        Args:
            query (str): Search query
            max_results (int): Maximum number of results to return
            region (str): Search region (e.g., 'us-en', 'uk-en', 'wt-wt')
            safesearch (str): Safe search level ('strict', 'moderate', 'off')
        
        Returns:
            list: List of search results or None if all providers fail
        """
        self.logger.info(f"Starting search for: {query}")
        
        # Cleanup expired cooldowns
        current_time = time.time()
        self.provider_cooldown = {k: v for k, v in self.provider_cooldown.items() if v > current_time}
        
        # Try providers in order until one succeeds
        attempts = 0
        max_attempts = len(self.search_providers)
        
        while attempts < max_attempts:
            provider = self._get_next_provider()
            attempts += 1
            
            self.logger.info(f"Trying provider {provider} (attempt {attempts})")
            
            try:
                if provider == 'duckduckgo':
                    results = self._search_with_duckduckgo(query, max_results, region, safesearch)
                elif provider == 'searx_public':
                    results = self._search_with_searx(query, max_results, region, safesearch)
                elif provider == 'bing_scraper':
                    results = self._search_with_bing_scraper(query, max_results, region, safesearch)
                elif provider == 'yandex_scraper':
                    results = self._search_with_yandex_scraper(query, max_results, region, safesearch)
                else:
                    continue
                
                if results and len(results) > 0:
                    self.logger.info(f"Successfully found {len(results)} results using {provider}")
                    return results
                
            except Exception as e:
                self.logger.error(f"Provider {provider} failed: {str(e)}")
                self._set_provider_cooldown(provider, 5)  # 5 минут таймаут для скрейперов
                continue
            
            # Small delay between attempts
            time.sleep(0.5)
        
        self.logger.error(f"All search providers failed for query: {query}")
        return None
    
    def search_news(self, query, max_results=10, region='wt-wt'):
        """
        Perform a news search using DuckDuckGo (fallback to regular search if fails)
        """
        try:
            self.logger.info(f"Performing news search for: {query}")
            
            with DDGS() as ddgs:
                news_results = list(ddgs.news(
                    keywords=query,
                    region=region,
                    max_results=max_results
                ))
            
            formatted_results = []
            for result in news_results:
                formatted_result = {
                    'title': result.get('title', ''),
                    'url': result.get('url', ''),
                    'snippet': result.get('body', ''),
                    'source': result.get('source', 'Unknown'),
                    'date': result.get('date', ''),
                    'type': 'news'
                }
                formatted_results.append(formatted_result)
            
            self.logger.info(f"Found {len(formatted_results)} news results for query: {query}")
            return formatted_results
            
        except Exception as e:
            self.logger.error(f"News search failed, falling back to regular search: {str(e)}")
            # Fallback to regular search
            regular_results = self.search(query, max_results, region)
            if regular_results:
                for result in regular_results:
                    result['type'] = 'news_fallback'
            return regular_results