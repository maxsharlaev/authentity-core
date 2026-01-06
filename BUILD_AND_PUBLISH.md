# Инструкция по сборке и публикации Docker-образа

## Быстрый старт

### 1. Сборка образа

```bash
# Из корневой директории проекта
docker build -t sso-app:latest .
```

### 2. Тестирование образа локально

```bash
# Запуск с docker-compose (для тестирования)
docker-compose up -d

# Или вручную с переменными окружения
docker run -d \
  -p 8000:8000 \
  -e POSTGRES_HOST=localhost \
  -e POSTGRES_PORT=5432 \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=sso_db \
  -e REDIS_HOST=localhost \
  -e REDIS_PORT=6379 \
  -e SECRET_KEY=test-secret-key \
  -e MASTER_KEY=test-master-key \
  sso-app:latest
```

### 3. Публикация в Registry

#### Docker Hub (публичный)

```bash
# Логин
docker login

# Тегирование
docker tag sso-app:latest your-username/sso-app:latest
docker tag sso-app:latest your-username/sso-app:v1.0.0

# Публикация
docker push your-username/sso-app:latest
docker push your-username/sso-app:v1.0.0
```

#### GitHub Container Registry (GHCR)

```bash
# Логин (нужен Personal Access Token)
echo $GITHUB_TOKEN | docker login ghcr.io -u USERNAME --password-stdin

# Тегирование
docker tag sso-app:latest ghcr.io/your-username/sso-app:latest
docker tag sso-app:latest ghcr.io/your-username/sso-app:v1.0.0

# Публикация
docker push ghcr.io/your-username/sso-app:latest
docker push ghcr.io/your-username/sso-app:v1.0.0
```

#### Приватный Registry

```bash
# Логин
docker login registry.example.com

# Тегирование
docker tag sso-app:latest registry.example.com/sso-app:latest
docker tag sso-app:latest registry.example.com/sso-app:v1.0.0

# Публикация
docker push registry.example.com/sso-app:latest
docker push registry.example.com/sso-app:v1.0.0
```

Подробнее о различных registry опциях см. [DOCKER_REGISTRY.md](./DOCKER_REGISTRY.md)

### 4. Использование в другом проекте

См. пример в [docker-compose.example.yml](./docker-compose.example.yml)

```yaml
services:
  sso:
    image: your-registry/sso-app:latest
    environment:
      - POSTGRES_HOST=sso_postgres
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=${SSO_POSTGRES_PASSWORD}
      - POSTGRES_DB=sso_db
      - REDIS_HOST=sso_redis
      - SECRET_KEY=${SSO_SECRET_KEY}
      - MASTER_KEY=${SSO_MASTER_KEY}
    depends_on:
      - sso_postgres
      - sso_redis
```

## Что делает entrypoint-скрипт

При запуске контейнера автоматически выполняется:

1. **Ожидание PostgreSQL** - проверяет доступность БД перед запуском
2. **Ожидание Redis** - проверяет доступность Redis (опционально)
3. **Запуск миграций** - автоматически применяет Alembic миграции
4. **Запуск приложения** - стартует FastAPI приложение

## Переменные окружения

### Обязательные:

- `POSTGRES_HOST` - хост PostgreSQL
- `POSTGRES_PORT` - порт PostgreSQL (по умолчанию 5432)
- `POSTGRES_USER` - пользователь БД
- `POSTGRES_PASSWORD` - пароль БД
- `POSTGRES_DB` - имя базы данных
- `REDIS_ENABLED` - включить/выключить Redis (по умолчанию true, установите false для работы без Redis)
- `REDIS_HOST` - хост Redis
- `REDIS_PORT` - порт Redis (по умолчанию 6379)
- `SECRET_KEY` - секретный ключ для JWT
- `MASTER_KEY` - мастер-ключ для внутреннего API

### Опциональные:

- `REDIS_DB` - номер БД Redis (по умолчанию 0)
- `CACHE_ENABLED` - включить/выключить кэширование (по умолчанию true)
- `ALGORITHM` - алгоритм JWT (по умолчанию HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES` - время жизни токена (по умолчанию 30)
- `TOKEN_EXPIRE_HOURS` - время жизни токена в часах (по умолчанию 24)
- `USER_KEY_EXPIRE_HOURS` - время жизни user key (по умолчанию 24)
- `INTERNAL_API_ALLOWED_IPS` - IP whitelist для внутреннего API

## Troubleshooting

### Проблема: "PostgreSQL is unavailable"
**Решение:** Убедитесь, что PostgreSQL запущен и доступен по указанному хосту/порту.

### Проблема: "Migration error"
**Решение:** 
- Проверьте подключение к БД
- Убедитесь, что пользователь БД имеет права на создание таблиц
- Проверьте логи контейнера: `docker logs sso-app`

### Проблема: "Redis is unavailable"
**Решение:** 
- Redis опционален - установите `REDIS_ENABLED=false` для работы без Redis
- Или установите `CACHE_ENABLED=false` для отключения кэширования
- Приложение продолжит работу без Redis, но без кэширования
- Если Redis указан, но недоступен, приложение автоматически отключит кэширование

### Проблема: "unauthorized: authentication required" при push
**Решение:** Выполните `docker login` для вашего registry.

## CI/CD примеры

### GitHub Actions

```yaml
name: Build and Push

on:
  push:
    tags:
      - 'v*'

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Login to GHCR
        uses: docker/login-action@v2
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      
      - name: Build and push
        uses: docker/build-push-action@v4
        with:
          context: .
          push: true
          tags: |
            ghcr.io/${{ github.repository }}/sso-app:latest
            ghcr.io/${{ github.repository }}/sso-app:${{ github.ref_name }}
```

### GitLab CI

```yaml
build:
  stage: build
  script:
    - docker login -u $CI_REGISTRY_USER -p $CI_REGISTRY_PASSWORD $CI_REGISTRY
    - docker build -t $CI_REGISTRY_IMAGE:latest .
    - docker build -t $CI_REGISTRY_IMAGE:$CI_COMMIT_TAG .
    - docker push $CI_REGISTRY_IMAGE:latest
    - docker push $CI_REGISTRY_IMAGE:$CI_COMMIT_TAG
  only:
    - tags
```

