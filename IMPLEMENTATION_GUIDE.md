# Документация: Реализация двухуровневого API и трёх типов ключей

## Оглавление

1. [Обзор архитектуры](#обзор-архитектуры)
2. [Типы ключей](#типы-ключей)
3. [Двухуровневый API](#двухуровневый-api)
4. [Структура проекта](#структура-проекта)
5. [Изменения в моделях данных](#изменения-в-моделях-данных)
6. [Реализация](#реализация)
7. [Конфигурация](#конфигурация)
8. [Примеры использования](#примеры-использования)
9. [Миграция данных](#миграция-данных)
10. [Безопасность](#безопасность)

---

## Обзор архитектуры

### Двухуровневый API

Система разделена на два уровня API с разными требованиями к безопасности и доступности:

**1. Внутренний API (`/api/internal/*`)**
- Для управления проектами и ресурсами
- Требует мастер-ключ или ключ проекта
- Доступ ограничен по IP-адресам (whitelist)
- Используется администраторами и сервисами

**2. Внешний API (`/api/v1/*`)**
- Для проверки авторизации и пермишшенов
- Требует ключ проекта или ключ пользователя
- Публичный доступ
- Используется клиентскими приложениями и внешними сервисами

---

## Типы пользователей

Система поддерживает два типа пользователей, определяемых по полю `project_id` в модели User:

**1. Зеро-пользователи (Zero Users)**
- `project_id = NULL` в модели User
- Создаются через мастер-ключ
- Могут создавать проекты (теоретически)
- Системные администраторы
- Управляют проектами и пользователями системы

**2. Пользователи проекта (Project Users)**
- `project_id != NULL` в модели User (указывает проект, в котором был создан)
- Создаются через ключ проекта
- Ограничены проектами, в которых созданы
- Могут быть добавлены в другие проекты позже
- Обычные пользователи приложений

### Логика разделения

```python
# Определение типа пользователя
if user.project_id is None:
    # Зеро-пользователь - может создавать проекты
    is_zero_user = True
else:
    # Пользователь проекта - создан в конкретном проекте
    is_zero_user = False
    created_in_project = user.project_id
```

---

## Типы ключей

### Мастер-ключ (Master Key)

**Назначение:**
- Создание и удаление проектов
- Создание зеро-пользователей (системных администраторов)
- Управление пользователями системы
- Назначение пользователей в проекты
- Ротация секретов проектов
- Управление мастер-ключами

**Характеристики:**
- Генерируется один раз при настройке системы
- **Хранится в переменных окружения (.env), НЕ в базе данных**
- Не имеет привязки к проекту
- Не является токеном в таблице Token
- Валидируется напрямую из конфигурации
- Можно ротировать через изменение .env и перезапуск сервиса

**Пример использования:**
```python
# Создание проекта
POST /api/internal/projects
Authorization: Bearer <master-key>
```

### Ключ проекта (Project Key)

**Назначение:**
- Создание пользователей проекта (для конкретного проекта)
- Создание групп пользователей
- Управление внешними объектами
- Назначение пермишшенов
- Управление пользователями в группах
- Получение списка пермишшенов для групп/пользователей

**Характеристики:**
- **Хранится прямо в модели Project (поле `secret`)**
- Генерируется автоматически при создании проекта
- Один ключ на проект (единственный экземпляр)
- **Без срока действия** (бессрочный)
- Используется редко (только для настройки схемы пермишшенов)
- Также используется для логина пользователей (`project_secret` в LoginRequest)
- Не является токеном в таблице Token
- Может быть перегенерирован с использованием Master Key или предыдущего ключа проекта

**Пример использования:**
```python
# Создание группы
POST /api/internal/projects/{project_id}/groups
Authorization: Bearer <project-key>
```

### Ключ пользователя (User Key)

**Назначение:**
- Проверка пермишшенов пользователя
- Получение информации о пользователе
- Получение списка проектов пользователя
- Получение пермишшенов пользователя

**Характеристики:**
- Выдаётся через `/api/v1/auth/login`
- Привязан к пользователю в контексте проекта
- Короткий срок жизни (24 часа)
- Автоматически отзывается при logout

**Пример использования:**
```python
# Проверка пермишшена
POST /api/v1/permissions/check
Authorization: Bearer <user-key>
```

---

## Двухуровневый API

### Внутренний API (`/api/internal/*`)

**Требования:**
- Мастер-ключ или ключ проекта
- IP-whitelist (middleware проверка)
- Не публикуется в документации для внешних клиентов

**Эндпоинты:**

#### Управление проектами (мастер-ключ)
```
POST   /api/internal/projects              - Создать проект
GET    /api/internal/projects              - Список всех проектов
GET    /api/internal/projects/{id}         - Информация о проекте
PUT    /api/internal/projects/{id}         - Обновить проект
DELETE /api/internal/projects/{id}         - Удалить проект
POST   /api/internal/projects/{id}/rotate  - Ротировать секрет проекта
```

#### Управление пользователями (мастер-ключ)
```
POST   /api/internal/users                 - Создать зеро-пользователя (project_id = NULL)
GET    /api/internal/users                 - Список всех пользователей
GET    /api/internal/users/{id}            - Информация о пользователе
PUT    /api/internal/users/{id}            - Обновить пользователя
DELETE /api/internal/users/{id}            - Удалить пользователя
```
#### Управление проектами (ключ проекта)
```
GET    /api/internal/projects/{id}         - Информация о проекте
PUT    /api/internal/projects/{id}         - Обновить проект
POST   /api/internal/projects/{id}/rotate  - Ротировать секрет проекта
```
#### Управление пользователями проекта (ключ проекта)
```
POST   /api/internal/projects/{id}/users              - Создать пользователя проекта (project_id = {id})
GET    /api/internal/projects/{id}/users              - Список пользователей проекта
PUT    /api/internal/projects/{id}/users/{user_id}    - Обновить пользователя проекта
DELETE /api/internal/projects/{id}/users/{user_id}    - Удалить пользователя из проекта
```

#### Управление связями проект-пользователь (мастер-ключ или ключ проекта)
```
POST   /api/internal/projects/{id}/users/{user_id}    - Добавить пользователя в проект (создать связь UserToProject)
DELETE /api/internal/projects/{id}/users/{user_id}    - Удалить пользователя из проекта (удалить связь UserToProject)
GET    /api/internal/projects/{id}/users              - Список всех пользователей проекта (через UserToProject)
```

#### Управление группами (ключ проекта)
```
POST   /api/internal/projects/{id}/groups            - Создать группу
GET    /api/internal/projects/{id}/groups             - Список групп
GET    /api/internal/projects/{id}/groups/{group_id}  - Информация о группе
PUT    /api/internal/projects/{id}/groups/{group_id}  - Обновить группу
DELETE /api/internal/projects/{id}/groups/{group_id}  - Удалить группу
```

#### Управление внешними объектами (ключ проекта)
```
POST   /api/internal/projects/{id}/external-objects            - Создать объект
GET    /api/internal/projects/{id}/external-objects            - Список объектов
GET    /api/internal/projects/{id}/external-objects/{obj_id}   - Информация об объекте
PUT    /api/internal/projects/{id}/external-objects/{obj_id}   - Обновить объект
DELETE /api/internal/projects/{id}/external-objects/{obj_id}   - Удалить объект
```

#### Управление пермишшенами (ключ проекта)
```
POST   /api/internal/projects/{id}/permissions              - Создать пермишшен
GET    /api/internal/projects/{id}/permissions              - Список пермишшенов
PUT    /api/internal/projects/{id}/permissions/{perm_id}     - Обновить пермишшен
DELETE /api/internal/projects/{id}/permissions/{perm_id}     - Удалить пермишшен
```

#### Управление пользователями в группах (ключ проекта)
```
POST   /api/internal/projects/{id}/groups/{group_id}/users/{user_id}    - Добавить в группу
DELETE /api/internal/projects/{id}/groups/{group_id}/users/{user_id}    - Удалить из группы
GET    /api/internal/projects/{id}/groups/{group_id}/users              - Список пользователей группы
```

#### Управление ключами проекта (мастер-ключ)
```
PUT    /api/internal/projects/{id}/rotate-key      - Ротировать ключ проекта (опционально)
```
**Примечание:** Ключ проекта генерируется автоматически при создании проекта и хранится в `project.secret`. Эндпоинты для создания/удаления ключей не нужны, так как один ключ на проект. Тот же `secret` используется и для логина пользователей.

### Внешний API (`/api/v1/*`)

**Требования:**
- Ключ проекта или ключ пользователя
- Публичный доступ (без IP-лимитирования)
- Публичная документация

**Эндпоинты:**

#### Аутентификация (публичный)
```
POST   /api/v1/auth/login        - Получить ключ пользователя
POST   /api/v1/auth/logout       - Отозвать ключ пользователя
```

#### Информация о пользователе (ключ пользователя)
```
GET    /api/v1/auth/me           - Информация о текущем пользователе
GET    /api/v1/auth/me/projects  - Список проектов пользователя
```

#### Проверка пермишшенов (ключ пользователя)
```
POST   /api/v1/permissions/check              - Проверить пермишшен
GET    /api/v1/permissions/me                 - Все пермишшены пользователя
GET    /api/v1/permissions/me?entity_id={id}   - Пермишшены для объекта
```

#### Получение пермишшенов пользователя (ключ проекта)
```
GET    /api/v1/users/{user_id}/permissions              - Все пермишшены пользователя
GET    /api/v1/users/{user_id}/permissions?entity_id={id} - Пермишшены для объекта
```

#### Получение пермишшенов группы (ключ проекта)
```
GET    /api/v1/projects/{id}/groups/{group_id}/permissions - Пермишшены группы
```

#### Информация о проекте (ключ проекта)
```
GET    /api/v1/projects/{id}                  - Информация о проекте
GET    /api/v1/projects/{id}/groups           - Список групп проекта
```

---

## Структура проекта

### Новая структура директорий

```
sso-project/
├── api/
│   ├── __init__.py
│   ├── internal/              # Внутренний API
│   │   ├── __init__.py
│   │   ├── projects.py       # Управление проектами
│   │   ├── users.py          # Управление пользователями
│   │   ├── groups.py         # Управление группами
│   │   ├── permissions.py    # Управление пермишшенами
│   │   ├── external_objects.py # Управление внешними объектами
│   │   └── keys.py           # Управление ключами
│   └── external/              # Внешний API
│       ├── __init__.py
│       ├── auth.py           # Аутентификация
│       ├── permissions.py     # Проверка пермишшенов
│       └── info.py           # Информационные эндпоинты
├── auth/
│   ├── __init__.py
│   ├── token_service.py      # Обновлённый сервис токенов
│   ├── password_service.py
│   ├── auth_dependencies.py  # Обновлённые зависимости
│   └── key_validators.py     # Валидаторы для разных типов ключей
├── middleware/
│   ├── __init__.py
│   └── ip_whitelist.py       # IP whitelist middleware
├── database/
│   ├── models.py            # Обновлённые модели
│   └── ...
├── schemas/
│   ├── auth.py              # Обновлённые схемы
│   ├── keys.py              # Схемы для ключей
│   └── ...
└── ...
```

---

## Изменения в моделях данных


### Обновление модели User

```python
class User(Base):
    """Users table."""
    __tablename__ = "user"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False, unique=True)
    password = Column(String, nullable=False)  # Hashed password
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.ID"), nullable=True)  # NULL для зеро-пользователей
    
    # Relationships
    project = relationship("Project", foreign_keys=[project_id])  # Проект, в котором создан пользователь
    user_to_projects = relationship("UserToProject", back_populates="user", cascade="all, delete-orphan")
    user_to_user_groups = relationship("UserToUserGroup", back_populates="user", cascade="all, delete-orphan")
    user_permissions = relationship("UserPermissions", back_populates="user", cascade="all, delete-orphan")
    
    @property
    def is_zero_user(self) -> bool:
        """Проверка, является ли пользователь зеро-пользователем."""
        return self.project_id is None
```

**Логика:**
- `project_id = NULL` → Зеро-пользователь (может создавать проекты)
- `project_id != NULL` → Пользователь проекта (создан в конкретном проекте)


---

## Реализация

### 1. Создание middleware для IP-whitelist

```python
# middleware/ip_whitelist.py

from fastapi import Request, HTTPException, status
from ipaddress import ip_address, ip_network
from typing import List, Optional
from config import get_settings

settings = get_settings()

# IP whitelist из конфигурации
ALLOWED_NETWORKS = [
    ip_network("10.0.0.0/8"),      # Private network
    ip_network("172.16.0.0/12"),   # Private network
    ip_network("192.168.0.0/16"),  # Private network
    ip_network("127.0.0.0/8"),     # Localhost
]

async def check_ip_whitelist(request: Request):
    """
    Check if request IP is in whitelist.
    
    Raises:
        HTTPException: If IP is not allowed
    """
    client_ip = request.client.host
    
    # Handle X-Forwarded-For header (if behind proxy)
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        client_ip = forwarded_for.split(",")[0].strip()
    
    # Handle X-Real-IP header (alternative proxy header)
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        client_ip = real_ip.strip()
    
    try:
        ip = ip_address(client_ip)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid IP address"
        )
    
    # Check if IP is in allowed networks
    for network in ALLOWED_NETWORKS:
        if ip in network:
            return
    
    # Check additional IPs from config (if any)
    additional_ips = getattr(settings, "INTERNAL_API_ALLOWED_IPS", [])
    for allowed_ip in additional_ips:
        try:
            if ip == ip_address(allowed_ip):
                return
        except ValueError:
            continue
    
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="IP address not allowed for internal API"
    )
```

---

## Конфигурация

### Обновление config.py

```python
# config.py

from typing import List, Optional

class Settings(BaseSettings):
    """Application settings."""
    # ... existing settings ...
    
    # Internal API IP whitelist
    INTERNAL_API_ALLOWED_IPS: List[str] = []  # Additional IPs (e.g., ["203.0.113.0", "198.51.100.0"])
    
    # Master key from environment (required)
    MASTER_KEY: str  # Хранится в .env, НЕ в БД
    
    # User key settings
    USER_KEY_EXPIRE_HOURS: int = 24
    
    class Config:
        env_file = ".env"
        case_sensitive = True
```

### Пример .env файла

```bash
# Database
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=sso_db

# Master key (generate securely, store in .env)
MASTER_KEY=your-secure-master-key-here-generate-with-secrets-token-urlsafe

# Token settings
TOKEN_EXPIRE_HOURS=24
USER_KEY_EXPIRE_HOURS=24

# Internal API
INTERNAL_API_ALLOWED_IPS=203.0.113.0,198.51.100.0
```

---

## Примеры использования

### 1. Генерация мастер-ключа

**Мастер-ключ НЕ создаётся в БД, а генерируется и добавляется в .env файл.**

```python
# scripts/generate_master_key.py
import secrets

def generate_master_key():
    """Generate a secure master key."""
    master_key = secrets.token_urlsafe(64)
    print(f"Generated master key: {master_key}")
    print(f"\nAdd this to your .env file:")
    print(f"MASTER_KEY={master_key}")
    print(f"\n⚠️  IMPORTANT: Keep this key secure and never commit it to version control!")
    return master_key

if __name__ == "__main__":
    generate_master_key()
```

**Или через командную строку:**
```bash
python -c "import secrets; print('MASTER_KEY=' + secrets.token_urlsafe(64))"
```

**После генерации:**
1. Скопировать сгенерированный ключ
2. Добавить в `.env` файл как `MASTER_KEY=...`
3. Убедиться, что `.env` в `.gitignore`
4. Перезапустить приложение

### 2. Создание проекта (внутренний API)

```bash
curl -X POST "http://localhost:8000/api/internal/projects" \
  -H "Authorization: Bearer <master-key>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "My New Project"
  }'
```

### 3. Создание зеро-пользователя (внутренний API, мастер-ключ)

```bash
curl -X POST "http://localhost:8000/api/internal/users" \
  -H "Authorization: Bearer <master-key>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "admin",
    "password": "securepassword123"
  }'
```

**Результат:** Создан зеро-пользователь с `project_id = NULL`. Может создавать проекты.

### 4. Создание пользователя проекта (внутренний API, ключ проекта)

```bash
curl -X POST "http://localhost:8000/api/internal/projects/{project_id}/users" \
  -H "Authorization: Bearer <project-secret>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "projectuser",
    "password": "securepassword123"
  }'
```

**Результат:** Создан пользователь проекта с `project_id = {project_id}`. Автоматически добавлен в проект.

### 5. Создание группы (внутренний API)

```bash
curl -X POST "http://localhost:8000/api/internal/projects/{project_id}/groups" \
  -H "Authorization: Bearer <project-secret>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Developers"
  }'
```

### 6. Логин пользователя (внешний API)

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "testpassword123",
    "project_secret": "project-secret-uuid-here"
  }'
```

### 7. Проверка пермишшена (внешний API)

```bash
curl -X POST "http://localhost:8000/api/v1/permissions/check" \
  -H "Authorization: Bearer <user-key>" \
  -H "Content-Type: application/json" \
  -d '{
    "entity_id": "entity-uuid",
    "item_id": "optional-item-id",
    "required_permission": "read"
  }'
```

### 8. Получение пермишшенов группы (внешний API)

```bash
curl -X GET "http://localhost:8000/api/v1/projects/{project_id}/groups/{group_id}/permissions" \
  -H "Authorization: Bearer <project-key>"
```

---

## Безопасность

### Рекомендации

**1. Хранение ключей:**
- **Мастер-ключ:** Хранить ТОЛЬКО в переменных окружения (.env), НЕ в базе данных
- **Ключ проекта:** Хранится в модели Project (поле `secret`), генерируется автоматически при создании проекта. Используется и для логина пользователей, и для управления проектом.
- Никогда не коммитить в репозиторий (добавить .env в .gitignore)
- Использовать менеджер секретов в production (AWS Secrets Manager, HashiCorp Vault и т.д.)
- Ротировать при компрометации:
  - Мастер-ключ: изменить в .env и перезапустить сервис
  - Ключ проекта: через API эндпоинт ротации или напрямую в БД
- Генерировать через `secrets.token_urlsafe(64)` для безопасности

**2. IP-whitelist:**
- Настроить в конфигурации
- Использовать CIDR для диапазонов
- Учитывать X-Forwarded-For при использовании прокси

**3. Логирование:**
- Логировать использование мастер-ключей (всегда подозрительно)
- Логировать использование ключей проекта (редкое использование нормально)
- Логировать все операции внутреннего API
- Мониторинг подозрительной активности
- Логировать попытки использования неверных ключей

**4. Rate limiting:**
- Разные лимиты для внутреннего и внешнего API
- Более строгие лимиты для мастер-ключей

**5. Валидация ключей:**
- Мастер-ключ: сравнение с MASTER_KEY из .env
- Ключ проекта: поиск проекта по secret в БД (используется и для логина, и для управления)
- Ключ пользователя: проверка срока действия, проверка типа токена (USER), проверка привязки к проекту

---

## Чек-лист реализации

- [ ] Обновить модель User (добавить project_id для разделения зеро-пользователей и пользователей проекта)
- [ ] Обновить модель Project (убедиться, что secret имеет индекс для быстрого поиска)
- [ ] Создать валидаторы ключей (get_master_key из .env, get_project_key из Project)
- [ ] Создать middleware IP-whitelist
- [ ] Создать внутренний API (`api/internal/`)
- [ ] Создать внешний API (`api/external/`)
- [ ] Обновить main.py
- [ ] Обновить конфигурацию (добавить MASTER_KEY в Settings)
- [ ] Создать скрипт для генерации мастер-ключа (не в БД!)
- [ ] Добавить MASTER_KEY в .env файл
- [ ] Убедиться, что .env в .gitignore
- [ ] Обновить создание проекта (убедиться, что secret генерируется автоматически)
- [ ] Обновить документацию API
- [ ] Написать тесты

---

## Дополнительные заметки

### Ротация ключей

**Мастер-ключи:**
- Сгенерировать новый мастер-ключ (см. раздел "Генерация мастер-ключа")
- Обновить `.env` файл (или секреты в production)
- Перезапустить сервис
- Старый ключ автоматически перестанет работать

**Ключи проекта:**
- Обновить `project.secret` в БД (через API эндпоинт ротации или напрямую)
- Обновить конфигурацию сервисов, использующих ключ проекта
- Обновить все места, где используется `project_secret` для логина
- Старый ключ автоматически перестанет работать
- Примечание: Ключ проекта (secret) один на проект, ротация редкая

**Ключи пользователя:**
- Автоматически ротируются при каждом login
- Старые ключи отзываются при logout

### Мониторинг

Рекомендуется отслеживать:
- Количество запросов по типам ключей
- Использование мастер-ключей (всегда подозрительно, логировать все операции)
- Попытки доступа к внутреннему API с неразрешённых IP
- Попытки использования неверного мастер-ключа (возможные атаки)
- Частота использования ключей проекта

### Резервное копирование

- Регулярно делать бэкапы базы данных
- Хранить мастер-ключи в безопасном месте (password manager, менеджер секретов)
- **НЕ хранить мастер-ключи в базе данных**
- Документировать все созданные ключи проекта (но не мастер-ключи в БД)

---

**Версия документа:** 1.0  
**Дата создания:** 2025
**Автор:** SSO Project Team

