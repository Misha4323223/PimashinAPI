import logging
from duckduckgo_search import DDGS
import time
import requests
import json
from urllib.parse import quote
import random
import re
from russian_search import RussianSearchProvider

class SearchService:
    """Service class for handling multiple search providers with fallback"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        # Use multiple providers with Russian content enhancement
        self.search_providers = [
            'russian_search',
            'searx_public',
            'duckduckgo',
            'bing_scraper'
        ]
        
        # Initialize Russian search provider
        self.russian_provider = RussianSearchProvider()
        self.current_provider_index = 0
        self.provider_cooldown = {}
        
        # Russian language detection patterns
        self.russian_patterns = [
            re.compile(r'[а-яё]', re.IGNORECASE),
            re.compile(r'[А-ЯЁ]')
        ]
        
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

    def _is_russian_query(self, query):
        """Check if query contains Russian characters"""
        for pattern in self.russian_patterns:
            if pattern.search(query):
                return True
        return False
    
    def _optimize_query_for_russian(self, query):
        """Optimize query for Russian content if it contains Russian text"""
        # Don't modify the query here - let each provider handle it appropriately
        return query

    def _filter_russian_results(self, results, query):
        """Filter results to prioritize Russian content"""
        if not self._is_russian_query(query):
            return results
            
        russian_results = []
        english_results = []
        
        for result in results:
            title = result.get('title', '').lower()
            snippet = result.get('snippet', '').lower()
            url = result.get('url', '').lower()
            
            # Check if result contains Russian text or is from Russian domains
            has_russian = (
                any(pattern.search(title + snippet) for pattern in self.russian_patterns) or
                '.ru' in url or '.рф' in url or 
                'russia' in url or 'russian' in url
            )
            
            if has_russian:
                russian_results.append(result)
            else:
                english_results.append(result)
        
        # Return Russian results first, then English
        return russian_results + english_results

    def _search_with_duckduckgo(self, query, max_results, region, safesearch):
        """Search using DuckDuckGo with Russian language enforcement"""
        try:
            self.logger.info(f"Trying DuckDuckGo for: {query}")
            
            # Always use Russian region to get Russian results
            region = 'ru-ru'
            
            # For fresh content, add time filter and Russian sites
            enhanced_query = f'{query} (site:ru OR site:рф OR site:lenta.ru OR site:ria.ru OR site:tass.ru)'
            
            self.logger.info(f"Enhanced query for DDG: {enhanced_query}")
            
            with DDGS() as ddgs:
                # Для русских запросов ищем свежий контент за последний день
                timelimit = 'd' if self._is_russian_query(query) else None
                search_results = list(ddgs.text(
                    keywords=enhanced_query,
                    region=region,
                    safesearch=safesearch,
                    max_results=max_results,
                    timelimit=timelimit,
                    backend='lite'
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
            
            # Filter and prioritize Russian results
            filtered_results = self._filter_russian_results(formatted_results, query)
            return filtered_results
            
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
            
            # Always prioritize Russian content for ALL queries
            search_query = f'{query} (site:ru OR site:рф)'
            engines = 'yandex,google'  # Use Yandex first, then Google
            language = 'ru'
            
            params = {
                'q': search_query,
                'format': 'json',
                'categories': 'general',
                'engines': engines,
                'safesearch': '1' if safesearch == 'strict' else '0',
                'time_range': '',
                'language': language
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
            # For Russian queries, strongly enforce Russian sites
            search_query = query
            if self._is_russian_query(query):
                search_query = f'"{query}" (site:ru OR site:рф OR inurl:ru)'
            
            # Force Russian market and add site filters for ALL queries
            enhanced_query = f'{search_query} (site:ru OR site:рф OR lang:ru)'
            url = f"https://www.bing.com/search?q={quote(enhanced_query)}&count={max_results}&safesearch={safe_param}&mkt=ru-RU&setlang=ru&cc=ru&lr=lang_ru"
            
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
                'Accept-Language': 'ru-RU,ru;q=1.0,en;q=0.5',  # Prioritize Russian strongly
                'Accept-Encoding': 'gzip, deflate, br',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Cookie': 'SRCHLANG=ru; SRCHHPGUSR=SRCHLANG=ru'
            }
            
            # Yandex search URL - better for Russian content
            safe_param = '1' if safesearch == 'strict' else '0'
            # Yandex is best for Russian content - no need to modify query
            url = f"https://yandex.ru/search/?text={quote(query)}&numdoc={max_results}&family={safe_param}&lr=225&lang=ru"
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                html = response.text
                results = self._parse_yandex_results(html, max_results)
                return results
            else:
                raise Exception(f"HTTP {response.status_code}")
                
        except Exception as e:
            self.logger.error(f"Yandex scraper error: {str(e)}")
            self._set_provider_cooldown('yandex_scraper', 10)
            return None

    def _parse_yandex_results(self, html, max_results):
        """Parse Yandex HTML results"""
        import re
        
        results = []
        
        # Регулярные выражения для Yandex
        result_pattern = r'<div class="OrganicTitle[^"]*"[^>]*><a[^>]*href="([^"]*)"[^>]*><b>([^<]*)</b>([^<]*)</a></div>[^<]*<div class="OrganicTextContentSpan[^"]*">([^<]*)</div>'
        
        matches = re.findall(result_pattern, html, re.IGNORECASE | re.DOTALL)
        
        for i, (url, title_bold, title_rest, snippet) in enumerate(matches[:max_results]):
            title = (title_bold + title_rest).strip()
            snippet = snippet.strip()
            
            # Очистка HTML тегов
            title = re.sub(r'<[^>]+>', '', title).strip()
            snippet = re.sub(r'<[^>]+>', '', snippet).strip()
            
            if title and url:
                results.append({
                    'title': title,
                    'url': url,
                    'snippet': snippet,
                    'source': 'Yandex (scraper)'
                })
        
        return results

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
        
        # Optimize query for Russian content
        optimized_query = self._optimize_query_for_russian(query)
        if optimized_query != query:
            self.logger.info(f"Russian text detected, optimized query: {optimized_query}")
            query = optimized_query
        
        # Try providers in order, prioritize Yandex for Russian queries
        attempts = 0
        max_attempts = len(self.search_providers)
        
        # Use all providers but enhance them for Russian content
        providers_to_try = self.search_providers.copy()
        if self._is_russian_query(query):
            self.logger.info("Russian query detected, will prioritize Russian content")
        
        while attempts < max_attempts:
            if attempts < len(providers_to_try):
                provider = providers_to_try[attempts]
            else:
                provider = self._get_next_provider()
            attempts += 1
            
            self.logger.info(f"Trying provider {provider} (attempt {attempts})")
            
            try:
                if provider == 'russian_search':
                    results = self._search_with_russian_provider(query, max_results, region, safesearch)
                elif provider == 'searx_public':
                    results = self._search_with_searx(query, max_results, region, safesearch)
                elif provider == 'yandex_scraper':
                    results = self._search_with_yandex_scraper(query, max_results, region, safesearch)
                elif provider == 'duckduckgo':
                    # Skip DuckDuckGo for Russian queries as it returns wrong language results
                    if self._is_russian_query(query):
                        self.logger.info("Skipping DuckDuckGo for Russian query")
                        continue
                    results = self._search_with_duckduckgo(query, max_results, region, safesearch)
                elif provider == 'bing_scraper':
                    results = self._search_with_bing_scraper(query, max_results, region, safesearch)
                else:
                    continue
                
                if results and len(results) > 0:
                    # Filter results for Russian content if it's a Russian query
                    filtered_results = self._filter_russian_results(results, query)
                    self.logger.info(f"Successfully found {len(filtered_results)} results using {provider}")
                    return filtered_results
                
            except Exception as e:
                self.logger.error(f"Provider {provider} failed: {str(e)}")
                self._set_provider_cooldown(provider, 5)  # 5 минут таймаут для скрейперов
                continue
            
            # Small delay between attempts
            time.sleep(0.5)
        
        self.logger.error(f"All search providers failed for query: {query}")
        return None
    
    def _search_with_russian_provider(self, query, max_results, region, safesearch):
        """Search using specialized Russian provider"""
        try:
            self.logger.info(f"Trying Russian provider for: {query}")
            results = self.russian_provider.search_russian_content(query, max_results)
            
            if results and len(results) > 0:
                self.logger.info(f"Russian provider found {len(results)} results")
                return results
            else:
                self.logger.warning("Russian provider returned no results")
                return []
                
        except Exception as e:
            self.logger.error(f"Russian provider error: {str(e)}")
            return []
    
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