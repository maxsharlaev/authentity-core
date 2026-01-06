# Docker Registry Guide

Этот документ описывает различные варианты публикации Docker-образа SSO приложения в registry для использования в других проектах.

## Доступные Registry опции

### 1. Docker Hub (Публичный)

**Описание:** Бесплатный публичный registry от Docker. Подходит для открытых проектов.

**Преимущества:**
- Бесплатный для публичных репозиториев
- Простая интеграция
- Не требует дополнительной настройки
- Широко используется в сообществе

**Недостатки:**
- Публичные образы видны всем
- Ограничения на количество pull-запросов для бесплатных аккаунтов
- Меньше контроля над доступом

**Использование:**

```bash
# Логин
docker login

# Тегирование
docker tag sso-app:latest your-username/sso-app:latest
docker tag sso-app:latest your-username/sso-app:v1.0.0

# Публикация
docker push your-username/sso-app:latest
docker push your-username/sso-app:v1.0.0

# Использование в docker-compose
image: your-username/sso-app:latest
```

**URL формата:** `your-username/sso-app:tag`

---

### 2. Docker Hub (Приватный)

**Описание:** Приватные репозитории на Docker Hub (платно).

**Преимущества:**
- Приватность образов
- Простая интеграция
- Надежная инфраструктура

**Недостатки:**
- Платно (от $5/месяц)
- Ограничения на количество приватных репозиториев

**Использование:**

```bash
# Логин
docker login

# Тегирование (то же самое)
docker tag sso-app:latest your-username/sso-app:latest

# Публикация
docker push your-username/sso-app:latest

# Использование в docker-compose
image: your-username/sso-app:latest
```

**URL формата:** `your-username/sso-app:tag`

---

### 3. GitHub Container Registry (GHCR)

**Описание:** Registry от GitHub, интегрированный с GitHub репозиториями.

**Преимущества:**
- Бесплатный для публичных репозиториев
- Интеграция с GitHub Actions
- Приватные репозитории для GitHub Pro/Team
- Хорошая безопасность

**Недостатки:**
- Требует GitHub аккаунт
- Меньше известности чем Docker Hub

**Использование:**

```bash
# Логин (нужен Personal Access Token с правами write:packages)
echo $GITHUB_TOKEN | docker login ghcr.io -u USERNAME --password-stdin

# Тегирование
docker tag sso-app:latest ghcr.io/your-username/sso-app:latest
docker tag sso-app:latest ghcr.io/your-username/sso-app:v1.0.0

# Публикация
docker push ghcr.io/your-username/sso-app:latest
docker push ghcr.io/your-username/sso-app:v1.0.0

# Использование в docker-compose
image: ghcr.io/your-username/sso-app:latest
```

**URL формата:** `ghcr.io/your-username/sso-app:tag`

**Настройка приватности:**
- Публичный: репозиторий должен быть публичным
- Приватный: нужен GitHub Pro/Team аккаунт

---

### 4. GitLab Container Registry

**Описание:** Встроенный registry в GitLab.

**Преимущества:**
- Бесплатный для всех проектов GitLab
- Интеграция с CI/CD
- Приватность по умолчанию
- Неограниченное хранилище для публичных проектов

**Недостатки:**
- Требует GitLab аккаунт
- Меньше известности

**Использование:**

```bash
# Логин (используйте Personal Access Token или Deploy Token)
docker login registry.gitlab.com -u USERNAME -p TOKEN

# Тегирование
docker tag sso-app:latest registry.gitlab.com/your-username/sso-project/sso-app:latest
docker tag sso-app:latest registry.gitlab.com/your-username/sso-project/sso-app:v1.0.0

# Публикация
docker push registry.gitlab.com/your-username/sso-project/sso-app:latest

# Использование в docker-compose
image: registry.gitlab.com/your-username/sso-project/sso-app:latest
```

**URL формата:** `registry.gitlab.com/namespace/project/image:tag`

---

### 5. Amazon ECR (Elastic Container Registry)

**Описание:** Управляемый registry от AWS.

**Преимущества:**
- Интеграция с AWS сервисами
- Высокая доступность
- Широкие возможности управления доступом (IAM)
- Поддержка сканирования уязвимостей

**Недостатки:**
- Требует AWS аккаунт
- Платно (но дешево)
- Более сложная настройка

**Использование:**

```bash
# Настройка AWS CLI
aws configure

# Получение токена авторизации
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-east-1.amazonaws.com

# Создание репозитория (если еще не создан)
aws ecr create-repository --repository-name sso-app --region us-east-1

# Тегирование
docker tag sso-app:latest 123456789012.dkr.ecr.us-east-1.amazonaws.com/sso-app:latest

# Публикация
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/sso-app:latest

# Использование в docker-compose
image: 123456789012.dkr.ecr.us-east-1.amazonaws.com/sso-app:latest
```

**URL формата:** `ACCOUNT_ID.dkr.ecr.REGION.amazonaws.com/REPOSITORY:tag`

---

### 6. Google Container Registry (GCR) / Artifact Registry

**Описание:** Registry от Google Cloud.

**Преимущества:**
- Интеграция с GCP сервисами
- Хорошая производительность
- Поддержка сканирования уязвимостей

**Недостатки:**
- Требует GCP аккаунт
- Платно
- Более сложная настройка

**Использование (Artifact Registry - новый):**

```bash
# Настройка gcloud CLI
gcloud auth configure-docker REGION-docker.pkg.dev

# Создание репозитория
gcloud artifacts repositories create sso-repo \
    --repository-format=docker \
    --location=REGION \
    --description="SSO application repository"

# Тегирование
docker tag sso-app:latest REGION-docker.pkg.dev/PROJECT-ID/sso-repo/sso-app:latest

# Публикация
docker push REGION-docker.pkg.dev/PROJECT-ID/sso-repo/sso-app:latest

# Использование в docker-compose
image: REGION-docker.pkg.dev/PROJECT-ID/sso-repo/sso-app:latest
```

**URL формата:** `REGION-docker.pkg.dev/PROJECT-ID/REPOSITORY/IMAGE:tag`

---

### 7. Azure Container Registry (ACR)

**Описание:** Registry от Microsoft Azure.

**Преимущества:**
- Интеграция с Azure сервисами
- Хорошая безопасность
- Поддержка георепликации

**Недостатки:**
- Требует Azure аккаунт
- Платно
- Более сложная настройка

**Использование:**

```bash
# Логин
az acr login --name YOUR_REGISTRY_NAME

# Тегирование
docker tag sso-app:latest YOUR_REGISTRY_NAME.azurecr.io/sso-app:latest

# Публикация
docker push YOUR_REGISTRY_NAME.azurecr.io/sso-app:latest

# Использование в docker-compose
image: YOUR_REGISTRY_NAME.azurecr.io/sso-app:latest
```

**URL формата:** `REGISTRY_NAME.azurecr.io/IMAGE:tag`

---

### 8. Приватный Registry (Harbor, Nexus, etc.)

**Описание:** Self-hosted registry решения.

**Преимущества:**
- Полный контроль
- Приватность
- Нет зависимости от внешних сервисов
- Можно разместить в своей инфраструктуре

**Недостатки:**
- Требует собственный сервер
- Нужна поддержка и обслуживание
- Настройка сложнее

**Пример с Harbor:**

```bash
# Логин
docker login registry.example.com -u admin -p password

# Тегирование
docker tag sso-app:latest registry.example.com/sso/sso-app:latest

# Публикация
docker push registry.example.com/sso/sso-app:latest

# Использование в docker-compose
image: registry.example.com/sso/sso-app:latest
```

---

## Рекомендации по выбору Registry

### Для открытых проектов:
- **Docker Hub** (публичный) - самый популярный
- **GHCR** - если проект на GitHub

### Для приватных проектов:
- **GitLab Container Registry** - если используете GitLab
- **GHCR** - если есть GitHub Pro/Team
- **Docker Hub** (приватный) - простое решение

### Для корпоративных проектов:
- **ECR** - если используете AWS
- **GCR/Artifact Registry** - если используете GCP
- **ACR** - если используете Azure
- **Приватный Registry** - если нужен полный контроль

### Для CI/CD:
- Используйте registry, интегрированный с вашей платформой (GitHub Actions → GHCR, GitLab CI → GitLab Registry)

---

## Примеры публикации и использования

### Пример 1: Docker Hub (публичный)

```bash
# Сборка
docker build -t myusername/sso-app:latest .

# Публикация
docker push myusername/sso-app:latest

# Использование в другом проекте
# docker-compose.yml:
services:
  sso:
    image: myusername/sso-app:latest
    # ... остальная конфигурация
```

### Пример 2: GHCR

```bash
# Сборка
docker build -t ghcr.io/myusername/sso-app:latest .

# Публикация
docker push ghcr.io/myusername/sso-app:latest

# Использование в другом проекте
# docker-compose.yml:
services:
  sso:
    image: ghcr.io/myusername/sso-app:latest
    # ... остальная конфигурация
```

### Пример 3: Приватный registry

```bash
# Сборка
docker build -t registry.company.com/sso-app:latest .

# Публикация (требует авторизацию)
docker login registry.company.com
docker push registry.company.com/sso-app:latest

# Использование в другом проекте
# docker-compose.yml:
services:
  sso:
    image: registry.company.com/sso-app:latest
    # ... остальная конфигурация
```

---

## Best Practices

1. **Используйте теги версий:**
   ```bash
   docker tag sso-app:latest myregistry/sso-app:v1.0.0
   docker push myregistry/sso-app:v1.0.0
   ```

2. **Не используйте только `latest`:**
   - Всегда публикуйте с версией
   - `latest` может быть нестабильным

3. **Используйте semantic versioning:**
   - `v1.0.0` - стабильная версия
   - `v1.0.0-beta` - бета версия
   - `v1.0.0-rc1` - release candidate

4. **Настройте автоматическую публикацию через CI/CD:**
   - GitHub Actions для GHCR
   - GitLab CI для GitLab Registry
   - Jenkins/GitLab CI для других registry

5. **Используйте .dockerignore:**
   - Исключайте ненужные файлы из образа
   - Уменьшает размер образа

6. **Сканируйте образы на уязвимости:**
   - Многие registry предоставляют эту функцию
   - Используйте `docker scan` или встроенные инструменты

---

## Авторизация в приватных registry

### Docker Hub:
```bash
docker login
# Введите username и password
```

### GHCR:
```bash
echo $GITHUB_TOKEN | docker login ghcr.io -u USERNAME --password-stdin
```

### GitLab:
```bash
docker login registry.gitlab.com -u USERNAME -p TOKEN
```

### ECR:
```bash
aws ecr get-login-password --region REGION | docker login --username AWS --password-stdin ACCOUNT.dkr.ecr.REGION.amazonaws.com
```

---

## Troubleshooting

### Проблема: "unauthorized: authentication required"
**Решение:** Убедитесь, что вы залогинены:
```bash
docker login REGISTRY_URL
```

### Проблема: "denied: requested access to the resource is denied"
**Решение:** Проверьте права доступа к репозиторию в настройках registry.

### Проблема: "pull access denied"
**Решение:** При использовании приватного образа в docker-compose, убедитесь, что:
1. Вы залогинены на машине, где запускается docker-compose
2. У вас есть доступ к репозиторию

---

## Дополнительные ресурсы

- [Docker Hub Documentation](https://docs.docker.com/docker-hub/)
- [GitHub Container Registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)
- [GitLab Container Registry](https://docs.gitlab.com/ee/user/packages/container_registry/)
- [AWS ECR Documentation](https://docs.aws.amazon.com/ecr/)
- [Google Artifact Registry](https://cloud.google.com/artifact-registry/docs)

