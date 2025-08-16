// API Testing functionality for the Free Search API

class SearchAPI {
    constructor(baseUrl = '') {
        this.baseUrl = baseUrl;
        this.searchForm = document.getElementById('search-form');
        this.resultsSection = document.getElementById('results-section');
        this.loadingSpinner = document.getElementById('loading-spinner');
        this.searchResults = document.getElementById('search-results');
        this.resultsMeta = document.getElementById('results-meta');
        
        this.initializeEventListeners();
    }
    
    initializeEventListeners() {
        // Search form submission
        this.searchForm.addEventListener('submit', (e) => {
            e.preventDefault();
            this.performSearch();
        });
        
        // Clear button
        document.getElementById('clear-btn').addEventListener('click', () => {
            this.clearResults();
        });
        
        // Enter key in search input
        document.getElementById('search-query').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                this.performSearch();
            }
        });
    }
    
    async performSearch() {
        const query = document.getElementById('search-query').value.trim();
        const maxResults = parseInt(document.getElementById('max-results').value);
        const region = document.getElementById('region').value;
        const safesearch = document.getElementById('safesearch').value;
        
        if (!query) {
            this.showError('Пожалуйста, введите поисковый запрос');
            return;
        }
        
        // Show loading state
        this.showLoading();
        
        try {
            const searchData = {
                query: query,
                max_results: maxResults,
                region: region,
                safesearch: safesearch
            };
            
            const response = await fetch('/api/search', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(searchData)
            });
            
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.message || `HTTP error! status: ${response.status}`);
            }
            
            this.displayResults(data);
            
        } catch (error) {
            console.error('Search error:', error);
            this.showError(`Ошибка поиска: ${error.message}`);
        } finally {
            this.hideLoading();
        }
    }
    
    displayResults(data) {
        if (!data.results || data.results.length === 0) {
            this.showError('Результаты не найдены для вашего запроса');
            return;
        }
        
        // Update meta information
        const cacheStatus = data.cached ? `(из кэша, ${data.cache_age}с назад)` : '(свежие)';
        this.resultsMeta.textContent = `Найдено ${data.total_results} результатов ${cacheStatus}`;
        
        // Clear previous results
        this.searchResults.innerHTML = '';
        
        // Display each result
        data.results.forEach((result, index) => {
            const resultElement = this.createResultElement(result, index + 1);
            this.searchResults.appendChild(resultElement);
        });
        
        // Show results section
        this.resultsSection.style.display = 'block';
        this.resultsSection.scrollIntoView({ behavior: 'smooth' });
    }
    
    createResultElement(result, index) {
        const resultDiv = document.createElement('div');
        resultDiv.className = 'search-result';
        
        // Create URL object to get hostname
        let hostname = '';
        try {
            hostname = new URL(result.url).hostname;
        } catch (e) {
            hostname = result.url;
        }
        
        resultDiv.innerHTML = `
            <div class="d-flex justify-content-between align-items-start mb-2">
                <h5 class="mb-0">
                    <a href="${this.escapeHtml(result.url)}" target="_blank" rel="noopener noreferrer">
                        ${this.escapeHtml(result.title)}
                    </a>
                </h5>
                <small class="text-muted ms-2">#${index}</small>
            </div>
            <div class="url mb-2">
                <i data-feather="external-link" class="me-1" style="width: 14px; height: 14px;"></i>
                ${this.escapeHtml(hostname)}
            </div>
            <div class="snippet">
                ${this.escapeHtml(result.snippet)}
            </div>
        `;
        
        // Replace feather icons
        feather.replace();
        
        return resultDiv;
    }
    
    showLoading() {
        this.loadingSpinner.style.display = 'block';
        this.resultsSection.style.display = 'none';
        
        // Disable search button
        const searchBtn = document.getElementById('search-btn');
        searchBtn.disabled = true;
        searchBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status"></span>Поиск...';
    }
    
    hideLoading() {
        this.loadingSpinner.style.display = 'none';
        
        // Re-enable search button
        const searchBtn = document.getElementById('search-btn');
        searchBtn.disabled = false;
        searchBtn.innerHTML = '<i data-feather="search" class="me-2"></i>Поиск';
        
        // Replace feather icons
        feather.replace();
    }
    
    showError(message) {
        this.resultsSection.style.display = 'block';
        this.resultsMeta.textContent = '';
        this.searchResults.innerHTML = `
            <div class="alert alert-danger" role="alert">
                <i data-feather="alert-circle" class="me-2"></i>
                <strong>Ошибка:</strong> ${this.escapeHtml(message)}
            </div>
        `;
        
        // Replace feather icons
        feather.replace();
        
        this.resultsSection.scrollIntoView({ behavior: 'smooth' });
    }
    
    clearResults() {
        // Clear form
        document.getElementById('search-query').value = '';
        document.getElementById('max-results').value = '10';
        document.getElementById('region').value = 'wt-wt';
        document.getElementById('safesearch').value = 'moderate';
        
        // Hide results
        this.resultsSection.style.display = 'none';
        this.loadingSpinner.style.display = 'none';
        
        // Focus on search input
        document.getElementById('search-query').focus();
    }
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Health check functionality
class HealthChecker {
    constructor() {
        this.checkHealth();
        
        // Check health every 5 minutes
        setInterval(() => {
            this.checkHealth();
        }, 5 * 60 * 1000);
    }
    
    async checkHealth() {
        try {
            const response = await fetch('/api/health');
            const data = await response.json();
            
            if (response.ok && data.status === 'healthy') {
                this.updateHealthStatus('healthy', 'API работает нормально');
            } else {
                this.updateHealthStatus('warning', 'API может испытывать проблемы');
            }
        } catch (error) {
            console.warn('Health check failed:', error);
            this.updateHealthStatus('error', 'API не отвечает');
        }
    }
    
    updateHealthStatus(status, message) {
        // Create or update health indicator if needed
        let healthIndicator = document.getElementById('health-indicator');
        if (!healthIndicator) {
            healthIndicator = document.createElement('div');
            healthIndicator.id = 'health-indicator';
            healthIndicator.className = 'position-fixed bottom-0 end-0 m-3 p-2 rounded small';
            healthIndicator.style.zIndex = '1050';
            document.body.appendChild(healthIndicator);
        }
        
        // Remove existing classes
        healthIndicator.className = 'position-fixed bottom-0 end-0 m-3 p-2 rounded small';
        
        // Add status-specific classes and content
        switch (status) {
            case 'healthy':
                healthIndicator.className += ' bg-success text-white';
                healthIndicator.innerHTML = '<i data-feather="check-circle" class="me-1" style="width: 14px; height: 14px;"></i>' + message;
                break;
            case 'warning':
                healthIndicator.className += ' bg-warning text-dark';
                healthIndicator.innerHTML = '<i data-feather="alert-triangle" class="me-1" style="width: 14px; height: 14px;"></i>' + message;
                break;
            case 'error':
                healthIndicator.className += ' bg-danger text-white';
                healthIndicator.innerHTML = '<i data-feather="x-circle" class="me-1" style="width: 14px; height: 14px;"></i>' + message;
                break;
        }
        
        // Replace feather icons
        feather.replace();
        
        // Auto-hide success messages after 3 seconds
        if (status === 'healthy') {
            setTimeout(() => {
                if (healthIndicator && healthIndicator.classList.contains('bg-success')) {
                    healthIndicator.style.display = 'none';
                }
            }, 3000);
        } else {
            healthIndicator.style.display = 'block';
        }
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Initialize search API
    const searchAPI = new SearchAPI();
    
    // Initialize health checker
    const healthChecker = new HealthChecker();
    
    // Add some example queries for demonstration
    const searchInput = document.getElementById('search-query');
    const exampleQueries = [
        'искусственный интеллект',
        'веб разработка уроки',
        'изменение климата решения',
        'машинное обучение основы',
        'здоровые рецепты',
        'языки программирования 2025'
    ];
    
    // Set placeholder with rotating examples
    let currentExample = 0;
    setInterval(() => {
        if (searchInput.value === '') {
            searchInput.placeholder = `Попробуйте найти: "${exampleQueries[currentExample]}"`;
            currentExample = (currentExample + 1) % exampleQueries.length;
        }
    }, 3000);
    
    // Add keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        // Ctrl/Cmd + K to focus search
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            searchInput.focus();
        }
        
        // Escape to clear results
        if (e.key === 'Escape') {
            searchAPI.clearResults();
        }
    });
    
    console.log('Бесплатный Поиск API - Готов к использованию!');
    console.log('Нажмите Ctrl+K (Cmd+K на Mac) для фокуса на поиске');
    console.log('Нажмите Escape для очистки результатов');
});

// GitHub Integration Functions
function showInstallGuide() {
    const modal = document.createElement('div');
    modal.className = 'modal fade';
    modal.id = 'installModal';
    modal.innerHTML = `
        <div class="modal-dialog modal-lg">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title">🚀 Быстрая установка</h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body">
                    <div class="mb-4">
                        <h6>1. Клонируйте репозиторий:</h6>
                        <div class="bg-dark p-3 rounded position-relative">
                            <code>git clone [your-repository-url]</code>
                        </div>
                    </div>
                    <div class="mb-4">
                        <h6>2. Установите зависимости:</h6>
                        <div class="bg-dark p-3 rounded position-relative">
                            <code>cd free-search-api && pip install Flask Flask-CORS requests duckduckgo-search beautifulsoup4 gunicorn</code>
                        </div>
                    </div>
                    <div class="mb-4">
                        <h6>3. Запустите сервер:</h6>
                        <div class="bg-dark p-3 rounded position-relative">
                            <code>python main.py</code>
                        </div>
                    </div>
                    <div class="alert alert-success">
                        <strong>Готово!</strong> Сервис запущен на <code>http://localhost:5000</code>
                    </div>
                </div>
            </div>
        </div>
    `;
    document.body.appendChild(modal);
    new bootstrap.Modal(modal).show();
    modal.addEventListener('hidden.bs.modal', () => document.body.removeChild(modal));
}

function showAPIExamples() {
    const modal = document.createElement('div');
    modal.className = 'modal fade';
    modal.id = 'examplesModal';
    modal.innerHTML = `
        <div class="modal-dialog modal-xl">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title">📋 Примеры интеграции</h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body">
                    <ul class="nav nav-tabs mb-3">
                        <li class="nav-item">
                            <button class="nav-link active" data-bs-toggle="tab" data-bs-target="#python-tab">Python</button>
                        </li>
                        <li class="nav-item">
                            <button class="nav-link" data-bs-toggle="tab" data-bs-target="#js-tab">JavaScript</button>
                        </li>
                        <li class="nav-item">
                            <button class="nav-link" data-bs-toggle="tab" data-bs-target="#curl-tab">cURL</button>
                        </li>
                    </ul>
                    <div class="tab-content">
                        <div class="tab-pane active" id="python-tab">
                            <pre class="bg-dark text-light p-3 rounded"><code>import requests

def search(query, max_results=10):
    response = requests.post('http://localhost:5000/api/search', 
                           json={'query': query, 'max_results': max_results})
    return response.json()

# Использование
results = search("программирование Python")
for result in results['results']:
    print(f"Заголовок: {result['title']}")
    print(f"URL: {result['url']}")
    print("-" * 50)</code></pre>
                        </div>
                        <div class="tab-pane" id="js-tab">
                            <pre class="bg-dark text-light p-3 rounded"><code>async function search(query, maxResults = 10) {
    const response = await fetch('http://localhost:5000/api/search', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({query, max_results: maxResults})
    });
    return await response.json();
}

// Использование
search("веб разработка").then(data => {
    data.results.forEach(result => {
        console.log(result.title, result.url);
    });
});</code></pre>
                        </div>
                        <div class="tab-pane" id="curl-tab">
                            <pre class="bg-dark text-light p-3 rounded"><code>curl -X POST http://localhost:5000/api/search \\
  -H "Content-Type: application/json" \\
  -d '{"query": "машинное обучение", "max_results": 5}'</code></pre>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
    document.body.appendChild(modal);
    new bootstrap.Modal(modal).show();
    modal.addEventListener('hidden.bs.modal', () => document.body.removeChild(modal));
}
