"""CR-1: US-10, сохранность доски и изоляция владельцев."""
import pytest
from sqlalchemy.orm import Session
from models.models import Investigation


def seed(api):
    client, engine = api
    data = client.post('/investigations/', json={
        'title': 'Закупка автобусов', 'description': 'Контракт № 17'
    }).json()
    board = {'cards': [{'id': 'card-17', 'title': 'Контракт № 17'}],
             'texts': [], 'images': [], 'connections': []}
    with Session(engine) as db:
        row = db.get(Investigation, data['id'])
        row.board_data = board
        db.commit()
    return data['id'], board


def test_archive_restore_preserves_materials(api):
    client, engine = api
    id_, board = seed(api)
    assert [x['id'] for x in client.get('/investigations/').json()] == [id_]
    assert client.post(f'/investigations/{id_}/archive').status_code == 200
    assert client.get('/investigations/').json() == []
    archived = client.get('/investigations/?archived=true').json()
    assert [x['id'] for x in archived] == [id_]
    assert archived[0]['board_data'] == board
    assert client.get('/investigations/?archived=true').json() == archived
    assert client.post(f'/investigations/{id_}/restore').status_code == 200
    assert client.get('/investigations/?archived=true').json() == []
    restored = client.get('/investigations/').json()[0]
    assert restored['id'] == id_
    assert restored['title'] == 'Закупка автобусов'
    assert restored['description'] == 'Контракт № 17'
    assert restored['board_data'] == board
    with Session(engine) as db:
        assert db.get(Investigation, id_).is_archived is False


@pytest.mark.parametrize('action,initial', [('archive', False), ('restore', True)])
def test_foreign_investigation_is_not_changed(api, action, initial):
    client, engine = api
    id_, board = seed(api)
    with Session(engine) as db:
        row = db.get(Investigation, id_)
        row.user_id = 99
        row.is_archived = initial
        db.commit()
    response = client.post(f'/investigations/{id_}/{action}')
    assert response.status_code == 404
    assert response.json() == {'detail': 'Investigation not found'}
    assert client.get('/investigations/').json() == []
    assert client.get('/investigations/?archived=true').json() == []
    with Session(engine) as db:
        row = db.get(Investigation, id_)
        assert row.is_archived is initial
        assert row.board_data == board


@pytest.mark.parametrize('action', ['archive', 'restore'])
def test_missing_investigation(api, action):
    client, _ = api
    response = client.post(f'/investigations/99999/{action}')
    assert response.status_code == 404
    assert response.json() == {'detail': 'Investigation not found'}


def test_invalid_archive_filter_does_not_change_data(api):
    client, _ = api
    id_, _ = seed(api)
    assert client.get('/investigations/?archived=invalid').status_code == 422
    assert [x['id'] for x in client.get('/investigations/').json()] == [id_]
