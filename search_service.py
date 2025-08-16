import logging
from duckduckgo_search import DDGS
import time

class SearchService:
    """Service class for handling DuckDuckGo searches"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def search(self, query, max_results=10, region='wt-wt', safesearch='moderate'):
        """
        Perform a web search using DuckDuckGo
        
        Args:
            query (str): Search query
            max_results (int): Maximum number of results to return
            region (str): Search region (e.g., 'us-en', 'uk-en', 'wt-wt')
            safesearch (str): Safe search level ('strict', 'moderate', 'off')
        
        Returns:
            list: List of search results or None if error
        """
        try:
            self.logger.info(f"Performing search for: {query}")
            
            # Create DDGS instance
            with DDGS() as ddgs:
                # Perform the search
                search_results = list(ddgs.text(
                    keywords=query,
                    region=region,
                    safesearch=safesearch,
                    max_results=max_results
                ))
            
            # Format results
            formatted_results = []
            for result in search_results:
                formatted_result = {
                    'title': result.get('title', ''),
                    'url': result.get('href', ''),
                    'snippet': result.get('body', ''),
                    'source': 'DuckDuckGo'
                }
                formatted_results.append(formatted_result)
            
            self.logger.info(f"Found {len(formatted_results)} results for query: {query}")
            return formatted_results
            
        except Exception as e:
            self.logger.error(f"Search error for query '{query}': {str(e)}")
            return None
    
    def search_news(self, query, max_results=10, region='wt-wt'):
        """
        Perform a news search using DuckDuckGo
        
        Args:
            query (str): Search query
            max_results (int): Maximum number of results to return
            region (str): Search region
        
        Returns:
            list: List of news results or None if error
        """
        try:
            self.logger.info(f"Performing news search for: {query}")
            
            with DDGS() as ddgs:
                news_results = list(ddgs.news(
                    keywords=query,
                    region=region,
                    max_results=max_results
                ))
            
            # Format news results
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
            self.logger.error(f"News search error for query '{query}': {str(e)}")
            return None
