# 🚀 Установка и настройка

## Минимальная установка (2 минуты)

```bash
# 1. Клонируйте репозиторий
git clone https://github.com/yourusername/free-search-api.git
cd free-search-api

# 2. Установите Python зависимости
pip install Flask Flask-CORS requests duckduckgo-search beautifulsoup4 gunicorn

# 3. Запустите сервер
python main.py
```

Готово! Сервис запущен на `http://localhost:5000`

## Автоматическая установка

### Через pip (рекомендуется)
```bash
pip install -r requirements.txt
python main.py
```

### Через conda
```bash
conda install flask flask-cors requests beautifulsoup4
pip install duckduckgo-search gunicorn
python main.py
```

## Проверка установки

Откройте браузер и перейдите по адресу: `http://localhost:5000`

Или протестируйте API:
```bash
curl -X POST http://localhost:5000/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "тест", "max_results": 3}'
```

## Возможные проблемы

### Порт 5000 занят
Измените порт в `main.py`:
```python
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)  # Вместо 5000
```

### Проблемы с зависимостями
```bash
pip install --upgrade pip
pip install --force-reinstall Flask Flask-CORS requests
```

### Python версия
Требуется Python 3.8+. Проверьте версию:
```bash
python --version
```

## Продакшн установка

### С Gunicorn
```bash
gunicorn --bind 0.0.0.0:5000 --workers 4 main:app
```

### Systemd сервис
Создайте файл `/etc/systemd/system/search-api.service`:
```ini
[Unit]
Description=Free Search API
After=network.target

[Service]
User=www-data
WorkingDirectory=/path/to/free-search-api
ExecStart=/usr/bin/python3 main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Активируйте сервис:
```bash
sudo systemctl enable search-api
sudo systemctl start search-api
```

## Docker установка

```bash
# Создайте Dockerfile
cat > Dockerfile << EOF
FROM python:3.9-slim
WORKDIR /app
COPY . .
RUN pip install Flask Flask-CORS requests duckduckgo-search beautifulsoup4 gunicorn
EXPOSE 5000
CMD ["python", "main.py"]
EOF

# Соберите и запустите
docker build -t search-api .
docker run -p 5000:5000 search-api
```

## Переменные окружения

Создайте файл `.env` для настроек:
```bash
# Опциональные настройки
SESSION_SECRET=your-secret-key-here
FLASK_ENV=production
PORT=5000
```

## Готово! 

Ваш сервис запущен и готов к использованию. Проверьте документацию в браузере или используйте API напрямую.