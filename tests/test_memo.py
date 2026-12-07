from app import MemoItem


def test_index(client):
    response = client.get("/")

    assert response.status_code == 200

# F-01
def test_new_memo(client):
    response = client.get("/memo/new")

    assert response.status_code == 200

def test_new_memo_post(client, app):
    response = client.post("/memo/new", data={
        "title": "テストメモ",
        "body": "テスト本文"
    })

    with app.app_context():
        items = MemoItem.query.all()

    assert response.status_code == 302
    assert "テストメモ" in response.get_data(as_text=True)


def test_unknown_url(client):
    response = client.get("/unknown")

    assert response.status_code == 404

def test_not_allowed_method(client):
    response = client.post("/")

    assert response.status_code == 405
