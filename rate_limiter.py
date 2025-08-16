import time
from collections import defaultdict
import threading

class RateLimiter:
    """Simple in-memory rate limiter"""
    
    def __init__(self, max_requests=100, time_window=3600):
        """
        Initialize rate limiter
        
        Args:
            max_requests (int): Maximum requests per time window
            time_window (int): Time window in seconds (default: 1 hour)
        """
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = defaultdict(list)
        self.lock = threading.Lock()
    
    def is_allowed(self, client_id):
        """
        Check if a request is allowed for the given client
        
        Args:
            client_id (str): Client identifier (usually IP address)
        
        Returns:
            bool: True if request is allowed, False otherwise
        """
        with self.lock:
            current_time = time.time()
            
            # Clean old requests
            self.requests[client_id] = [
                req_time for req_time in self.requests[client_id]
                if current_time - req_time < self.time_window
            ]
            
            # Check if under limit
            if len(self.requests[client_id]) < self.max_requests:
                self.requests[client_id].append(current_time)
                return True
            
            return False
    
    def get_remaining_requests(self, client_id):
        """
        Get remaining requests for a client
        
        Args:
            client_id (str): Client identifier
        
        Returns:
            int: Number of remaining requests
        """
        with self.lock:
            current_time = time.time()
            
            # Clean old requests
            self.requests[client_id] = [
                req_time for req_time in self.requests[client_id]
                if current_time - req_time < self.time_window
            ]
            
            return max(0, self.max_requests - len(self.requests[client_id]))
    
    def get_reset_time(self, client_id):
        """
        Get time when rate limit resets for a client
        
        Args:
            client_id (str): Client identifier
        
        Returns:
            int: Unix timestamp when limit resets
        """
        with self.lock:
            if client_id not in self.requests or not self.requests[client_id]:
                return int(time.time())
            
            oldest_request = min(self.requests[client_id])
            return int(oldest_request + self.time_window)
