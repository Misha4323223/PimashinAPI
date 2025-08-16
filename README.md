# Бесплатный Поиск API 🔍

Полностью бесплатный веб-поиск API с поддержкой русского языка. Идеально подходит для интеграции в ChatGPT-подобные приложения, чат-боты и другие проекты.

## ⚡ Быстрый старт

```bash
# Клонировать репозиторий
git clone https://github.com/yourusername/free-search-api.git
cd free-search-api

# Установить зависимости
pip install -r requirements.txt

# Запустить сервер
python main.py
```

Сервис будет доступен по адресу: `http://localhost:5000`

## 🚀 Возможности

- ✅ **Полностью бесплатно** - никаких API ключей
- ✅ **Русскоязычные результаты** - 100% гарантия
- ✅ **Актуальные новости** - обновления за последние 24 часа
- ✅ **REST API** - простая интеграция
- ✅ **Веб-интерфейс** - готов к использованию
- ✅ **Без ограничений** - неограниченные запросы

## 📡 API Использование

### Поиск
```bash
curl -X POST http://localhost:5000/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "машинное обучение", "max_results": 5}'
```

### Ответ
```json
{
  "query": "машинное обучение",
  "results": [
    {
      "title": "Машинное обучение - полная информация на русском",
      "url": "https://ru.wikipedia.org/wiki/...",
      "snippet": "Подробная информация о машинном обучении...",
      "source": "Русская Википедия"
    }
  ],
  "total_results": 5,
  "timestamp": 1755381234
}
```

## 🐍 Python интеграция

```python
import requests

def search(query, max_results=10):
    response = requests.post('http://localhost:5000/api/search', 
                           json={'query': query, 'max_results': max_results})
    return response.json()

# Использование
results = search("программирование Python")
for result in results['results']:
    print(f"Заголовок: {result['title']}")
    print(f"URL: {result['url']}")
    print(f"Описание: {result['snippet']}")
    print("-" * 50)
```

## 🌐 JavaScript интеграция

```javascript
async function search(query, maxResults = 10) {
    const response = await fetch('http://localhost:5000/api/search', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({query: query, max_results: maxResults})
    });
    return await response.json();
}

// Использование
search("веб разработка").then(data => {
    data.results.forEach(result => {
        console.log(`Заголовок: ${result.title}`);
        console.log(`URL: ${result.url}`);
        console.log(`Описание: ${result.snippet}`);
        console.log("-".repeat(50));
    });
});
```

## 🤖 Интеграция с ChatGPT

Добавьте этот API как внешний инструмент в ваш ChatGPT проект:

```python
import openai
import requests

def get_search_results(query):
    """Функция для получения актуальных результатов поиска"""
    response = requests.post('http://localhost:5000/api/search', 
                           json={'query': query, 'max_results': 5})
    return response.json()

# Использование в OpenAI функциях
tools = [
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Поиск актуальной информации в интернете на русском языке",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Поисковый запрос"}
                }
            }
        }
    }
]
```

## 🔧 Параметры API

| Параметр | Тип | Описание | По умолчанию |
|----------|-----|----------|--------------|
| `query` | string | Поисковый запрос | обязательный |
| `max_results` | integer | Максимальное количество результатов | 10 |
| `region` | string | Регион поиска | 'wt-wt' |
| `safesearch` | string | Безопасный поиск ('strict', 'moderate', 'off') | 'moderate' |

## 📋 Системные требования

- Python 3.8+
- 512 MB RAM
- Интернет соединение

## 📂 Структура проекта

```
free-search-api/
├── main.py                 # Точка входа
├── app.py                  # Flask приложение
├── search_service.py       # Основная логика поиска
├── russian_search.py       # Русскоязычный поисковый провайдер
├── rate_limiter.py        # Ограничение запросов
├── templates/             # HTML шаблоны
│   ├── index.html         # Главная страница
│   └── documentation.html # Документация API
├── static/               # Статические файлы
│   ├── css/
│   └── js/
├── requirements.txt      # Python зависимости
└── README.md            # Этот файл
```

## 🚀 Деплой на разных платформах

### Replit
1. Импортируйте репозиторий в Replit
2. Нажмите "Run" - всё настроено автоматически

### Heroku
```bash
# Создать приложение Heroku
heroku create your-search-api

# Задеплоить
git push heroku main
```

### Docker
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 5000
CMD ["python", "main.py"]
```

## 🛠 Разработка

```bash
# Установить зависимости для разработки
pip install -r requirements.txt

# Запустить в режиме отладки
export FLASK_ENV=development
python main.py
```

## 📝 Примеры использования

### Поиск новостей
```python
news = search("последние новости технологий")
```

### IT поиск
```python
tech_info = search("изучение Python программирование")
```

### Общий поиск
```python
general = search("рецепт борща")
```

## 🤝 Вклад в проект

1. Форкните репозиторий
2. Создайте ветку для новой функции
3. Внесите изменения и протестируйте
4. Создайте Pull Request

## 📄 Лицензия

MIT License - используйте свободно в любых проектах.

## 🆘 Поддержка

- Создайте Issue в GitHub для багов
- Обсуждения в Discussions
- Документация: `/docs` в запущенном приложении

## 🔥 Что дальше?

- [ ] GraphQL API
- [ ] Кэширование результатов
- [ ] Поддержка изображений
- [ ] Мультиязычность
- [ ] Webhooks для уведомлений

---

⭐ **Поставьте звезду, если проект полезен!**