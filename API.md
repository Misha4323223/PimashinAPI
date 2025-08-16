# 📡 API Документация

## Базовая информация

- **Базовый URL**: `http://localhost:5000`
- **Формат**: JSON
- **Аутентификация**: Не требуется
- **Лимиты**: Без ограничений

## Endpoints

### 🔍 Поиск

**POST** `/api/search`

Основной endpoint для поиска информации.

#### Запрос
```json
{
  "query": "поисковый запрос",
  "max_results": 10,
  "region": "wt-wt",
  "safesearch": "moderate"
}
```

#### Параметры

| Параметр | Тип | Обязательный | Описание | По умолчанию |
|----------|-----|-------------|----------|--------------|
| `query` | string | ✅ | Поисковый запрос | - |
| `max_results` | integer | ❌ | Количество результатов (1-20) | 10 |
| `region` | string | ❌ | Регион поиска | "wt-wt" |
| `safesearch` | string | ❌ | Фильтр контента: "strict", "moderate", "off" | "moderate" |

#### Ответ
```json
{
  "query": "машинное обучение",
  "results": [
    {
      "title": "Заголовок результата",
      "url": "https://example.com",
      "snippet": "Краткое описание результата...",
      "source": "Источник"
    }
  ],
  "total_results": 5,
  "region": "wt-wt",
  "safesearch": "moderate",
  "timestamp": 1755381234,
  "cached": false
}
```

#### Коды ответов

| Код | Описание |
|-----|----------|
| 200 | Успешный поиск |
| 400 | Неверные параметры запроса |
| 429 | Превышен лимит запросов |
| 500 | Внутренняя ошибка сервера |

### 📰 Поиск новостей

**POST** `/api/search/news`

Специализированный поиск новостей (если реализован).

#### Запрос
```json
{
  "query": "последние новости",
  "max_results": 5
}
```

#### Ответ
```json
{
  "query": "последние новости",
  "results": [
    {
      "title": "Заголовок новости",
      "url": "https://news.example.com",
      "snippet": "Краткое содержание новости...",
      "source": "Новостной источник",
      "date": "2025-08-16",
      "type": "news"
    }
  ],
  "total_results": 5
}
```

### 📊 Статистика сервиса

**GET** `/api/stats`

Получение статистики работы API.

#### Ответ
```json
{
  "total_searches": 1234,
  "uptime": "5 days, 3 hours",
  "version": "1.0.0",
  "status": "healthy"
}
```

## Примеры использования

### cURL
```bash
# Базовый поиск
curl -X POST http://localhost:5000/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "Python программирование", "max_results": 5}'

# Поиск с дополнительными параметрами
curl -X POST http://localhost:5000/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "новости ИИ", "max_results": 3, "safesearch": "strict"}'
```

### Python
```python
import requests

def search_api(query, max_results=10):
    url = "http://localhost:5000/api/search"
    payload = {
        "query": query,
        "max_results": max_results
    }
    
    response = requests.post(url, json=payload)
    
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Ошибка: {response.status_code}")
        return None

# Использование
results = search_api("машинное обучение", 5)
if results:
    for result in results['results']:
        print(f"Заголовок: {result['title']}")
        print(f"URL: {result['url']}")
        print(f"Описание: {result['snippet'][:100]}...")
        print("-" * 50)
```

### JavaScript/Node.js
```javascript
const axios = require('axios');

async function searchAPI(query, maxResults = 10) {
    try {
        const response = await axios.post('http://localhost:5000/api/search', {
            query: query,
            max_results: maxResults
        });
        
        return response.data;
    } catch (error) {
        console.error('Ошибка:', error.response?.data || error.message);
        return null;
    }
}

// Использование
(async () => {
    const results = await searchAPI("веб разработка", 5);
    if (results) {
        results.results.forEach(result => {
            console.log(`Заголовок: ${result.title}`);
            console.log(`URL: ${result.url}`);
            console.log(`Описание: ${result.snippet.substring(0, 100)}...`);
            console.log("-".repeat(50));
        });
    }
})();
```

### PHP
```php
<?php
function searchAPI($query, $maxResults = 10) {
    $url = 'http://localhost:5000/api/search';
    $data = [
        'query' => $query,
        'max_results' => $maxResults
    ];
    
    $options = [
        'http' => [
            'header' => "Content-Type: application/json\r\n",
            'method' => 'POST',
            'content' => json_encode($data)
        ]
    ];
    
    $context = stream_context_create($options);
    $result = file_get_contents($url, false, $context);
    
    if ($result === FALSE) {
        return null;
    }
    
    return json_decode($result, true);
}

// Использование
$results = searchAPI("PHP разработка", 5);
if ($results) {
    foreach ($results['results'] as $result) {
        echo "Заголовок: " . $result['title'] . "\n";
        echo "URL: " . $result['url'] . "\n";
        echo "Описание: " . substr($result['snippet'], 0, 100) . "...\n";
        echo str_repeat("-", 50) . "\n";
    }
}
?>
```

## Обработка ошибок

### Пример обработки ошибок в Python
```python
import requests

def safe_search(query):
    try:
        response = requests.post(
            'http://localhost:5000/api/search',
            json={'query': query, 'max_results': 5},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            return data['results']
        elif response.status_code == 429:
            print("Превышен лимит запросов. Попробуйте позже.")
            return []
        else:
            print(f"Ошибка API: {response.status_code}")
            return []
            
    except requests.exceptions.Timeout:
        print("Таймаут запроса")
        return []
    except requests.exceptions.ConnectionError:
        print("Ошибка соединения")
        return []
    except Exception as e:
        print(f"Неожиданная ошибка: {e}")
        return []
```

## Лимиты и ограничения

- **Максимум результатов**: 20 за запрос
- **Таймаут**: 30 секунд на запрос
- **Размер запроса**: До 1 MB
- **Rate limit**: 100 запросов в час (по умолчанию)

## Безопасность

- Все запросы логируются для мониторинга
- IP адреса отслеживаются для предотвращения злоупотреблений
- CORS включен для веб-интеграций
- Входные данные валидируются и очищаются

## Поддержка

- 📖 Полная документация: `/docs` в браузере
- 🐛 Сообщения об ошибках: GitHub Issues
- 💬 Вопросы и обсуждения: GitHub Discussions