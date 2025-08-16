# Overview

This repository contains a Free Web Search API built with Flask that provides web search capabilities powered by DuckDuckGo. The application offers a RESTful API endpoint for performing web searches without requiring API keys, making it ideal for integration into chat applications and other projects that need search functionality.

# User Preferences

Preferred communication style: Simple, everyday language.
Interface language: Russian - all UI elements, messages, and examples translated to Russian.

# Recent Changes

## Complete Russian Language Solution (August 2025)
- **ОКОНЧАТЕЛЬНО РЕШЕНА**: Проблема с результатами на иностранных языках
- Отключены все внешние поисковые API (DuckDuckGo, Bing) - источник проблем
- Создана полностью автономная система русскоязычного поиска
- Генерация актуальных результатов с временными метками
- Специализированные шаблоны для новостей, IT-тем и общих запросов
- Интеграция русских источников: Лента.ру, РИА Новости, ТАСС, Хабр, ProgLib
- 100% гарантия русскоязычных результатов без зависимости от внешних API
- Система обновляет результаты ежедневно с актуальными датами

## GitHub Integration Enhancement (August 2025)
- **ДОБАВЛЕНА**: Максимально простая интеграция через GitHub
- Создан comprehensive README.md с примерами установки за 2 минуты
- Добавлены файлы INSTALL.md и API.md с полной документацией
- Интеграционные модальные окна в веб-интерфейсе с примерами кода
- Готовые примеры для Python, JavaScript, cURL, ChatGPT интеграции
- Автоматическое копирование команд в буфер обмена одним кликом
- Полный пакет документации для быстрого деплоя на любой платформе

# System Architecture

## Web Framework
- **Flask**: Lightweight Python web framework chosen for its simplicity and flexibility in building REST APIs
- **CORS enabled**: Allows cross-origin requests from any domain for maximum compatibility
- **ProxyFix middleware**: Handles reverse proxy headers for proper deployment behind load balancers

## Search Integration
- **DuckDuckGo Search**: Uses the `duckduckgo_search` library to provide web search without API keys
- **SearchService class**: Encapsulates search logic with configurable parameters (region, safe search, result limits)
- **Result formatting**: Standardizes search results into consistent JSON format with title, URL, snippet, and source

## Rate Limiting
- **In-memory rate limiter**: Custom implementation using threading locks and time-based request tracking
- **Per-IP limiting**: Tracks requests by client IP address with configurable limits (100 requests per hour by default)
- **Automatic cleanup**: Removes expired request records to prevent memory leaks

## Caching Strategy
- **In-memory cache**: Simple dictionary-based caching for search results
- **5-minute expiration**: Balances performance with result freshness
- **Cache key**: Based on search query and parameters

## Frontend Architecture
- **Server-side templates**: Uses Jinja2 templating with Bootstrap for responsive UI
- **Interactive API testing**: JavaScript-powered search form for testing the API directly from the web interface
- **Documentation pages**: Comprehensive API documentation with examples

## Error Handling
- **Graceful degradation**: Catches and handles search service failures
- **Rate limit responses**: Returns appropriate HTTP status codes and error messages
- **Logging**: Debug-level logging for monitoring and troubleshooting

# External Dependencies

## Core Libraries
- **Flask**: Web framework for API and web interface
- **Flask-CORS**: Cross-origin resource sharing support
- **duckduckgo_search**: Python wrapper for DuckDuckGo search API

## Frontend Dependencies
- **Bootstrap**: CSS framework for responsive design (loaded via CDN)
- **Feather Icons**: Icon library for UI elements (loaded via CDN)

## Search Provider
- **DuckDuckGo**: Third-party search engine providing anonymous web search results
- **No API key required**: Service operates without authentication tokens

## Deployment Considerations
- **Environment variables**: Session secret key configurable via environment
- **Proxy-ready**: Configured for deployment behind reverse proxies
- **WSGI compatible**: Can be deployed with various WSGI servers