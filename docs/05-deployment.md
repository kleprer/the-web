# ЛР6. Выпуск и демонстрация

## Подготовка

Работа ведётся в lab-6 от main со слитыми ЛР1–ЛР5. Код и документация в архиве —
кандидат выпуска; PR, merge, CI и тег выполняются командой в GitHub.
Нужны Docker с Compose v2, Git и сеть при первой сборке. Освободить порты 8080,
8000, 9001. MinIO собирается из исходников существующим minio/Dockerfile;
первая сборка может быть долгой. Сервисы из предыдущей версии сначала остановить.

Корневой .env необязателен для локальной демонстрации. Допустимые параметры:

```dotenv
SECRET_KEY=replace-with-your-local-random-key
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=minioadmin123
```

Сохранить SECRET_KEY между перезапусками. При смене учётных данных уже созданного
MinIO проверить доступ отдельно. Настоящие секреты не помещать в Git.
Учебные аккаунты создаются только при пустой таблице пользователей: admin/admin123,
manager/manager123, user/user123. Существующие пароли при запуске не сбрасываются.

## Два режима

Из корня репозитория:

```bash
docker compose config --quiet
docker compose run --build --rm -T tests
docker compose up --build app
```

`tests` не имеет dependencies или томов приложения: 17 тестов, SQLite в памяти,
файлы во временном каталоге. Процесс pytest — команда контейнера, его код выхода
передаётся Compose. Проверить сразу после команды в PowerShell: `$LASTEXITCODE`.

`app` — nginx с собранным React; автоматически запускаются backend и MinIO.
Backend ждёт здорового MinIO, app ждёт backend. SQLite хранится в /data/journal.db
в томе database_data. Для готовности открыть http://localhost:8080 и
http://localhost:8000/health. Во втором терминале выполнить `docker compose ps`:
app/backend/minio должны быть healthy. Swagger: http://localhost:8000/docs.

Браузер посылает запросы на /api того же origin; nginx передаёт их backend:8000.
Старые backend/Dockerfile и frontend/Dockerfile не используются корневым Compose.
Внешний NewsAPI не нужен обязательным FR и без ключа может быть недоступен.

## Демонстрационные данные

Войти user/user123. Создать «Закупка автобусов» / «Контракт № 17»; добавить две
карточки и связь. Добавить событие «Подписан контракт № 17» на 15.10.2026.
Для FR-5 подготовить любой небольшой настоящий PDF. Например, в браузере открыть
страницу с текстом «Контракт № 17», Печать → Сохранить как PDF → demo.pdf.
Загрузить его в хранилище расследования, заполнить обязательные поля, скачать.
В PowerShell сравнить:

```powershell
Get-FileHash .\demo.pdf -Algorithm SHA256
Get-FileHash "$HOME\Downloads\demo.pdf" -Algorithm SHA256
```

Использовать фактическое имя скачанной копии. Хэши должны совпасть.
Для регистрации выбрать свободные логин/почту. Для назначения ролей войти admin.
Пройти каждую строку таблицы docs/04-testing.md; записать реальные ID и наблюдения.
Для архива проверить и состояние после перезагрузки страницы, и сохранность карточек.

## Остановка и сохранность

```bash
docker compose down
```

Данные остаются в именованных томах. Повторный запуск должен сохранить записи.
`docker compose down -v` уничтожает учебные данные: для обычной остановки не применять.
При проверке чистой копии использовать новое имя проекта Compose, чтобы случайно
не переиспользовать тома прежней установки.

## Приёмка итогового коммита

После ревью, успешного CI и merge lab-6 → main скопировать SHA итогового коммита.
В новом каталоге:

```bash
git clone https://github.com/kleprer/the-web.git the-web-release
cd the-web-release
git switch --detach <SHA>
```

В PowerShell задать уникальное имя для чистых томов:

```powershell
$env:COMPOSE_PROJECT_NAME = "the-web-release-check"
```

Выбрать новое имя, если такое уже использовали. Запустить оба режима командами
выше, заполнить ручную таблицу. Если есть дефект — исправить отдельным PR и
повторить приёмку нового SHA. Только после успеха:

```bash
git tag lab-6
git push origin refs/tags/lab-6
```

В комментарии слитого PR указать фактические SHA, тег, URL прогона CI, число тестов
из чистого clone и признаки готовности (healthy, форма входа, сценарии таблицы).
Не подставлять локальный журнал вместо результата контейнеров.

## Источники конфигурации

- https://docs.docker.com/compose/how-tos/profiles/
- https://docs.docker.com/compose/how-tos/startup-order/
- https://docs.docker.com/reference/cli/docker/compose/run/
