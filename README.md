# Kittygram (расширенная версия)

Монорепозиторий: Django REST API (приложения `cats`, расширение `tags`), React-фронтенд и продакшен-окружение на Docker Compose с Nginx, PostgreSQL и Adminer.

## Запуск в Docker (продакшен-стек)

### Требования

- [Docker](https://docs.docker.com/get-docker/) и [Docker Compose](https://docs.docker.com/compose/install/) (плагин V2).

### Подготовка

1. Склонируйте репозиторий и перейдите в корень проекта (рядом с `docker-compose.production.yml`).

2. Создайте файл `.env` в корне репозитория. Шаблон переменных — в [.env.example](.env.example). Скопируйте его и подставьте свои значения:

   ```text
   copy .env.example .env
   ```

   На Linux/macOS: `cp .env.example .env`.

3. Убедитесь, что в `.env` заданы как минимум переменные из примера: доступ к PostgreSQL, `DB_HOST=db`, `DB_PORT=5432`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` (для браузера укажите реальный origin, например `http://localhost:8081`), при необходимости блок `DJANGO_SUPERUSER_*` для первого администратора.

### Сборка и запуск

```powershell
docker compose -f docker-compose.production.yml up -d --build
```

- Без `--build` Compose поднимет уже собранные образы (удобно для повторного старта после остановки).
- После изменений в коде backend/frontend или в `requirements.txt` снова используйте `up -d --build`.

При старте контейнера `backend` автоматически выполняется `migrate`; при заданных `DJANGO_SUPERUSER_*` создаётся суперпользователь (если записи ещё нет). Статика Django собирается при **сборке** образа backend; если именованный том `static_volume` был создан пустым и админка отображается без стилей, один раз выполните:

```powershell
docker compose -f docker-compose.production.yml exec backend python manage.py collectstatic --noinput
```

### Сервисы и порты

| Сервис   | Порт (хост) | Назначение                          |
|----------|-------------|-------------------------------------|
| Nginx    | 8081        | SPA, `/api/`, `/admin/`, статика   |
| Adminer  | 8080        | Веб-интерфейс к PostgreSQL          |
| Backend  | —           | Gunicorn только внутри сети Compose |
| PostgreSQL | —         | Только внутри сети Compose          |

Остановка:

```powershell
docker compose -f docker-compose.production.yml down
```

Данные БД сохраняются в томе `postgres_data`.

---

## Локальный запуск без Docker

Проект можно поднять вручную: нужны локально установленные **Python 3.11+**, **Node.js** (для фронта удобно LTS, как в Docker-сборке, например 18), **PostgreSQL** — в `settings.py` указан движок `postgresql`, отдельной конфигурации под SQLite нет.

### Backend

1. Создайте БД в PostgreSQL и пользователя с правами на неё.

2. В каталоге `kittygram_backend` создайте виртуальное окружение, установите зависимости:

   ```powershell
   cd kittygram_backend
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

   На Linux/macOS активация: `source venv/bin/activate`.

3. Задайте переменные окружения (или файл `.env` в `kittygram_backend`, если используете пакет вроде `django-environ`; в текущей конфигурации Django читает `os.environ` — проще всего экспортировать переменные в shell). Нужны как минимум: `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `DB_HOST` (например `localhost`), `DB_PORT`, `DEBUG=1` для отладки, `ALLOWED_HOSTS=127.0.0.1,localhost`, при работе форм с другого origin — `CSRF_TRUSTED_ORIGINS`.

4. Выполните миграции и при необходимости создайте суперпользователя:

   ```powershell
   python manage.py migrate
   python manage.py createsuperuser
   ```

5. Запуск сервера разработки:

   ```powershell
   python manage.py runserver
   ```

   API по умолчанию: `http://127.0.0.1:8000`.

### Frontend

1. В каталоге `kittygram_frontend`:

   ```powershell
   npm install
   npm run start
   ```

2. В [kittygram_frontend/src/utils/constants.js](kittygram_frontend/src/utils/constants.js) задан базовый URL API (`http://127.0.0.1:8000`). Для локальной связки «фронт на другом порту + бэкенд на 8000» при ошибках CORS может понадобиться настроить заголовки на стороне Django или прокси в CRA — это стандартная схема для разработки.

Для продакшен-сборки фронта без Docker: `npm run build` — готовые файлы окажутся в `kittygram_frontend/build`; раздачу статики и прокси к API нужно настроить на своём веб-сервере отдельно.

---

## Структура репозитория

- `kittygram_backend/` — Django, DRF, Djoser, теги (`tags`), документация Swagger/Redoc.
- `kittygram_frontend/` — React-приложение.
- `nginx/` — конфиг и образ Nginx для Compose.
- `docker-compose.production.yml` — описание продакшен-стека.
