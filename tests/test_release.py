"""ЛР6: обязательные FR через настоящие HTTP-роутеры и JWT.
SQLite изолирована; файловое хранилище — временный каталог, без MinIO.
"""
from datetime import datetime
import importlib

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from database import Base, get_db
from models.models import User
from api import auth, investigation, board, timeline, user
from config import S3Config


@pytest.fixture
def release_client(tmp_path, monkeypatch):
    monkeypatch.setattr(S3Config, 'is_configured', staticmethod(lambda: False))
    files = importlib.import_module('api.files')
    monkeypatch.setattr(files, 's3_service', None)
    monkeypatch.setattr(files, 'UPLOAD_DIR', str(tmp_path))
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        db.add(User(username='admin', email='admin@example.com',
                    password_hash=User.get_password_hash('admin123'),
                    created_at=datetime.now(), roles=['admin'], is_active=True))
        db.commit()
    app = FastAPI()
    for module in (auth, investigation, board, timeline, user, files):
        app.include_router(module.router)
    def test_db():
        with Session(engine) as db:
            yield db
    app.dependency_overrides[get_db] = test_db
    try:
        with TestClient(app) as client:
            yield client
    finally:
        engine.dispose()


def register(client, name='reporter'):
    response = client.post('/auth/signup', json={
        'username': name, 'password': 'Example123!', 'email': f'{name}@example.com'})
    assert response.status_code == 200
    return response.json(), {'Authorization': 'Bearer ' + response.json()['access_token']}


def create(client, headers):
    response = client.post('/investigations/', headers=headers, json={
        'title': 'Закупка автобусов', 'description': 'Контракт № 17'})
    assert response.status_code == 200
    return response.json()['id']


def test_fr1_fr9_signup_login_and_list(release_client):
    c = release_client
    account, _ = register(c)
    response = c.post('/auth/login', json={'username': 'reporter', 'password': 'Example123!'})
    assert response.status_code == 200
    assert response.json()['user_id'] == account['user_id']
    headers = {'Authorization': 'Bearer ' + response.json()['access_token']}
    assert c.get('/investigations/', headers=headers).json() == []
    assert c.post('/auth/login', json={'username': 'reporter', 'password': 'wrong'}).status_code == 401
    assert c.get('/investigations/').status_code == 401


def test_fr9_duplicate_registration(release_client):
    c = release_client
    register(c)
    response = c.post('/auth/signup', json={'username': 'reporter', 'password': 'x', 'email': 'new@example.com'})
    assert response.status_code == 400


def test_fr2_fr3_board_links_persist(release_client):
    c = release_client
    _, headers = register(c)
    id_ = create(c, headers)
    state = {'cards': [{'id': 'a', 'title': 'Источник А'}, {'id': 'b', 'title': 'Источник Б'}],
             'connections': [{'id': 'ab', 'start': {'elementId': 'a', 'type': 'card'}, 'end': {'elementId': 'b', 'type': 'card'}}], 'texts': [], 'images': []}
    assert c.put(f'/board/{id_}/state', headers=headers, json={'board_data': state}).status_code == 200
    assert c.get(f'/board/{id_}/state', headers=headers).json()['board_data'] == state
    assert c.get('/investigations/', headers=headers).json()[0]['title'] == 'Закупка автобусов'


def test_fr4_timeline_persists_and_missing_title_rejected(release_client):
    c = release_client
    _, headers = register(c)
    id_ = create(c, headers)
    event = {'title': 'Подписан контракт № 17', 'event_date': '2026-10-15T12:00:00'}
    url = f'/timelines/{id_}/events'
    assert c.post(url, headers=headers, json=event).status_code == 200
    rows = c.get(url, headers=headers).json()
    assert len(rows) == 1 and rows[0]['title'] == event['title']
    assert rows[0]['event_date'].startswith('2026-10-15')
    assert c.post(url, headers=headers, json={'event_date': event['event_date']}).status_code == 422
    assert len(c.get(url, headers=headers).json()) == 1


def test_fr5_upload_download_bytes(release_client):
    c = release_client
    _, headers = register(c)
    id_ = create(c, headers)
    content = b'%PDF-1.4\nLab6 demonstration file\n%%EOF'
    response = c.post(f'/files/upload/{id_}', headers=headers,
                      files={'file': ('contract.pdf', content, 'application/pdf')},
                      data={'title': 'Контракт № 17'})
    assert response.status_code == 200
    file_id = response.json()['id']
    downloaded = c.get(f'/files/download/{file_id}', headers=headers)
    assert downloaded.status_code == 200
    assert downloaded.content == content


def test_fr8_assign_manager_persists_for_demo_username(release_client):
    c = release_client
    target, user_headers = register(c, 'user')
    login = c.post('/auth/login', json={'username': 'admin', 'password': 'admin123'})
    assert login.status_code == 200
    admin_headers = {'Authorization': 'Bearer ' + login.json()['access_token']}
    payload = {'user_id': target['user_id'], 'roles': ['manager']}
    assert c.put('/auth/users/roles', headers=user_headers, json=payload).status_code == 403
    assert c.put('/auth/users/roles', headers=admin_headers, json=payload).status_code == 200
    rows = c.get('/auth/users/roles', headers=admin_headers).json()
    assert next(row for row in rows if row['id'] == target['user_id'])['roles'] == ['manager']
    # Второй путь списка раньше принудительно возвращал user к роли user.
    rows = c.get('/users/', headers=admin_headers).json()
    assert next(row for row in rows if row['id'] == target['user_id'])['roles'] == ['manager']
    assert c.post('/auth/login', json={'username': 'user', 'password': 'Example123!'}).json()['roles'] == ['manager']


def test_fr10_archive_with_real_login(release_client):
    c = release_client
    _, headers = register(c)
    id_ = create(c, headers)
    state = {'cards': [{'id': '17', 'title': 'Контракт № 17'}], 'connections': [], 'texts': [], 'images': []}
    assert c.put(f'/board/{id_}/state', headers=headers, json={'board_data': state}).status_code == 200
    assert c.post(f'/investigations/{id_}/archive', headers=headers).status_code == 200
    assert c.get('/investigations/', headers=headers).json() == []
    assert c.get('/investigations/?archived=true', headers=headers).json()[0]['id'] == id_
    assert c.post(f'/investigations/{id_}/restore', headers=headers).status_code == 200
    assert c.get('/investigations/', headers=headers).json()[0]['id'] == id_
    assert c.get(f'/board/{id_}/state', headers=headers).json()['board_data'] == state
