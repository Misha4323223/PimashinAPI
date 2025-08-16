import os
import logging
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from werkzeug.middleware.proxy_fix import ProxyFix
import time
from search_service import SearchService
from rate_limiter import RateLimiter

# Configure logging
logging.basicConfig(level=logging.DEBUG)

# Create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key-change-in-production")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Enable CORS for all routes
CORS(app, origins="*")

# Initialize services
search_service = SearchService()
rate_limiter = RateLimiter()

# Cache for search results
search_cache = {}
CACHE_DURATION = 300  # 5 minutes

@app.route('/')
def index():
    """Main documentation page"""
    return render_template('index.html')

@app.route('/docs')
def documentation():
    """Detailed API documentation"""
    return render_template('documentation.html')

@app.route('/api/search', methods=['GET', 'POST'])
def search_api():
    """Main search API endpoint"""
    try:
        # Get client IP for rate limiting
        client_ip = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
        
        # Check rate limit
        if not rate_limiter.is_allowed(client_ip):
            return jsonify({
                'error': 'Rate limit exceeded',
                'message': 'Too many requests. Please wait before making another search.',
                'retry_after': 60
            }), 429
        
        # Get search parameters
        if request.method == 'POST':
            data = request.get_json()
            if not data:
                return jsonify({
                    'error': 'Invalid request',
                    'message': 'JSON body required for POST requests'
                }), 400
            query = data.get('query', '').strip()
            max_results = data.get('max_results', 10)
            region = data.get('region', 'wt-wt')
            safesearch = data.get('safesearch', 'moderate')
        else:
            query = request.args.get('q', '').strip()
            max_results = int(request.args.get('max_results', 10))
            region = request.args.get('region', 'wt-wt')
            safesearch = request.args.get('safesearch', 'moderate')
        
        # Validate query
        if not query:
            return jsonify({
                'error': 'Missing query',
                'message': 'Search query is required'
            }), 400
        
        if len(query) > 500:
            return jsonify({
                'error': 'Query too long',
                'message': 'Search query must be less than 500 characters'
            }), 400
        
        # Validate max_results
        if max_results < 1 or max_results > 50:
            return jsonify({
                'error': 'Invalid max_results',
                'message': 'max_results must be between 1 and 50'
            }), 400
        
        # Check cache
        cache_key = f"{query}:{max_results}:{region}:{safesearch}"
        current_time = time.time()
        
        if cache_key in search_cache:
            cached_result, cache_time = search_cache[cache_key]
            if current_time - cache_time < CACHE_DURATION:
                cached_result['cached'] = True
                cached_result['cache_age'] = int(current_time - cache_time)
                return jsonify(cached_result)
        
        # Perform search
        results = search_service.search(query, max_results, region, safesearch)
        
        if results is None:
            return jsonify({
                'error': 'Search failed',
                'message': 'Unable to perform search at this time. Please try again later.'
            }), 500
        
        # Prepare response
        response = {
            'query': query,
            'results': results,
            'total_results': len(results),
            'cached': False,
            'timestamp': int(current_time),
            'region': region,
            'safesearch': safesearch
        }
        
        # Cache the result
        search_cache[cache_key] = (response.copy(), current_time)
        
        # Clean old cache entries (simple cleanup)
        if len(search_cache) > 1000:
            old_keys = [k for k, (_, t) in search_cache.items() if current_time - t > CACHE_DURATION]
            for key in old_keys[:500]:  # Remove half of old entries
                search_cache.pop(key, None)
        
        return jsonify(response)
        
    except Exception as e:
        logging.error(f"Search API error: {str(e)}")
        return jsonify({
            'error': 'Internal server error',
            'message': 'An unexpected error occurred while processing your request'
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'DuckDuckGo Search API',
        'timestamp': int(time.time()),
        'version': '1.0.0'
    })

@app.route('/api/stats', methods=['GET'])
def api_stats():
    """Basic API statistics"""
    return jsonify({
        'cache_size': len(search_cache),
        'active_ips': len(rate_limiter.requests),
        'service_status': 'operational'
    })

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'error': 'Not found',
        'message': 'The requested endpoint does not exist'
    }), 404

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({
        'error': 'Method not allowed',
        'message': 'This endpoint does not support the requested HTTP method'
    }), 405

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'error': 'Internal server error',
        'message': 'An unexpected error occurred'
    }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
