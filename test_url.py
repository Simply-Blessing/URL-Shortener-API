import pytest
from main import app, db, URLShort

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.app_context():
        db.create_all()
    with app.test_client() as client:
        yield client
    with app.app_context():
        db.drop_all()


def test_create_short_url(client):
    data = {"original_url": "https://www.example.com"}
    response = client.post('/shorten', json=data)
    assert response.status_code == 200
    resp_data = response.get_json()
    assert resp_data['url'] == data['original_url']
    assert 'shortCode' in resp_data


def test_get_original_url(client):
    with app.app_context():
        url_entry = URLShort(original_url="https://www.example.com", short_code="ABC123")
        db.session.add(url_entry)
        db.session.commit()

        response = client.get(f'/shorten/{url_entry.short_code}')
        assert response.status_code == 200
        resp_data = response.get_json()
        assert resp_data['url'] == "https://www.example.com"


def test_update_short_url(client):
    with app.app_context():
        url_entry = URLShort(original_url="https://old.com", short_code="XYZ789")
        db.session.add(url_entry)
        db.session.commit()

        update_data = {"original_url": "https://new.com"}
        response = client.put(f'/shorten/{url_entry.short_code}', json=update_data)
        assert response.status_code == 200
        resp_data = response.get_json()
        assert resp_data['url'] == "https://new.com"


def test_delete_short_url(client):
    with app.app_context():
        url_entry = URLShort(original_url="https://delete.com", short_code="DEL123")
        db.session.add(url_entry)
        db.session.commit()

        response = client.delete(f'/shorten/{url_entry.short_code}')
        assert response.status_code == 204
        assert URLShort.query.filter_by(short_code="DEL123").first() is None


def test_redirect_url(client):
    with app.app_context():
        url_entry = URLShort(original_url="https://redirect.com", short_code="RED123")
        db.session.add(url_entry)
        db.session.commit()

        response = client.get(f'/{url_entry.short_code}')
        assert response.status_code == 302
        assert response.location == url_entry.original_url


def test_stats_url(client):
    with app.app_context():
        url_entry = URLShort(original_url="https://stats.com", short_code="STAT1", access_stats=5)
        db.session.add(url_entry)
        db.session.commit()

        response = client.get(f'/shorten/{url_entry.short_code}/stats')
        assert response.status_code == 200
        resp_data = response.get_json()
        assert resp_data['accessCount'] == 5

