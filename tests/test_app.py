from app import app

def test_home():
    with app.test_client() as client:
        assert client.get('/').status_code == 200
