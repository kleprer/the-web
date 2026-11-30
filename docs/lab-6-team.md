# Разделение ЛР6 и перенос файлов

Создать lab-6 от актуального main. Архив содержит только изменения; папку .git
не удалять. Не перезаписывать файлы с собственными более свежими правками без сравнения.

## Айса: backend, тестовый контейнер и CI

- Dockerfile (корневой): стадии backend/tests; frontend-стадии согласовать со Снежаной.
- .dockerignore, docker-compose.yaml: одна общая конфигурация, коммитить одному человеку.
- backend/requirements.txt: UTF-8, версии сохранены.
- backend/app/database.py: DATABASE_URL и постоянный том.
- backend/app/api/auth.py, backend/app/api/user.py: сохранение назначенных ролей.
- tests/test_release.py: обязательные FR через API, реальная авторизация.
- .github/workflows/lab-4.yml: запуск Compose + прежняя проверка frontend.
- .github/workflows/ci-cd.yml: старый pipeline только вручную (не использовать для выпуска).
- Дополнить фактический результат контейнерных тестов в docs/04-testing.md.

## Снежана: frontend, демонстрация и документация

- frontend/src/services/api.tsx: /api и пути без лишнего редиректа.
- frontend/src/pages/EvidenceStorage.tsx и components/EvidenceCard.tsx: ссылки загрузок /api.
- frontend/src/tests/services/api.test.ts: ожидаемые адреса /api.
- nginx.conf и стадии frontend-build/app корневого Dockerfile согласовать с Айсой.
- README.md, docs/04-testing.md, docs/05-deployment.md, CHANGELOG.md.
- Пройти все строки ручной таблицы, записать реальные результаты и ID.

Оба участника проверяют изменения друг друга. Общие Dockerfile/Compose/workflow
не заменять параллельно: сначала коммит Айсы, затем pull и правки Снежаны.

## PR

Заголовок: ЛР6 — контейнерный выпуск и проверка обязательных требований.
В описании дать ссылки на docs/04-testing.md, docs/05-deployment.md, Dockerfile,
docker-compose.yaml, tests/test_release.py. Указать исправление FR-8 и сохранение
сценария архива ЛР5. Фактические результаты CI/чистого clone добавлять после запусков.
Не писать, что выпуск полностью проверен, пока таблица ручной приёмки не заполнена.

## Что сделано в подготовленном архиве

17 серверных тестов пройдены локально. Полный Docker-прогон, удалённый CI,
Git-ветка, PR, слияние и тег не выполнялись средствами подготовки архива.
При первом запуске начинать с docker compose config --quiet.

Дополнительно локально прошли 13 frontend-тестов и производственная сборка.
