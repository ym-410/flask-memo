from app import db, MemoItem
import pytest


# F-01 メモ登録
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

        assert len(items) == 1
        assert items[0].title == "テストメモ"
        assert items[0].body == "テスト本文"
    assert response.status_code == 302
    assert response.location == "/"

# F-02 メモ一覧表示
def test_index(client, app):
    # Arrange
    with app.app_context():
        db.session.add_all([
            MemoItem(title="メモA", body="本文A"),
            MemoItem(title="メモB", body="本文B")
        ])
        db.session.commit()


    # Act
    response = client.get("/")

    # Assert
    assert response.status_code == 200
    assert "メモA" in response.get_data(as_text=True)
    assert "メモB" in response.get_data(as_text=True)

def test_index_empty(client):
    
    response = client.get("/")

    assert response.status_code == 200

# F-03 メモ更新・参照
def test_memo_get(client, app):
    # Arrange
    with app.app_context():
        item = MemoItem(title="メモA", body="本文A")
        db.session.add(item)
        db.session.commit()
        memo_id = item.id
    
    # Act
    response = client.get(f"/memo/{memo_id}")

    # Assert
    assert response.status_code == 200
    assert "メモA" in response.get_data(as_text=True)
    assert "本文A" in response.get_data(as_text=True)

def test_memo_update(client, app):
    # Arrange
    with app.app_context():
        item = MemoItem(title="メモA", body="本文B")
        db.session.add(item)
        db.session.commit()
        memo_id = item.id
    
    # Act
    response = client.post(f"/memo/{memo_id}", data = {
        "title": "メモC",
        "body": "本文D"
    })

    # Assert
    assert response.status_code == 302
    assert response.location == "/"

    with app.app_context():
        assert MemoItem.query.count() == 1

        item = db.session.get(MemoItem, memo_id)

        assert item is not None
        assert item.title == "メモC"
        assert item.body == "本文D"

# F-04 メモ削除
def test_memo_delete(client, app):

    # Arrange
    with app.app_context():
        item1 = MemoItem(title="メモA", body="本文A")
        item2 = MemoItem(title="メモB", body="本文B")
        db.session.add_all([item1, item2])
        db.session.commit()

        memo_id1 = item1.id
        memo_id2 = item2.id

    # Act
    response = client.post(f"/memo/{memo_id1}/delete")

    # Assert 
    with app.app_context():
        assert MemoItem.query.count() == 1

        item1 = db.session.get(MemoItem, memo_id1)
        item2 = db.session.get(MemoItem, memo_id2)

        assert item1 is None
        assert item2 is not None


    assert response.status_code == 302
    assert response.location == "/"

# V-01/E-06 パラメータ欠落
def test_new_memo_missing_title(client, app):
    
    # Act
    response = client.post("/memo/new", data={
        "body": "本文A"
    })

    # Assert 
    assert response.status_code == 400
    
    with app.app_context():
        assert MemoItem.query.count() == 0

# V-02/V-03/E-01 空文字・空白
@pytest.mark.parametrize("value", ["", " ", "   ", "\t", "\n"])
def test_new_memo_invalid_title(client, app, value):
    response = client.post("/memo/new", data={
        "title": value,
        "body": "本文A"
    })

    assert response.status_code == 400
    with app.app_context():
        assert MemoItem.query.count() == 0

# V-04/E-02 タイトル文字数制限
@pytest.mark.parametrize("length, status, count", [
    (1, 302, 1),
    (49, 302, 1),
    (50, 302, 1),
    (51, 400, 0)
])
def test_new_memo_title_length(client, app, length, status, count):
    # Arrange
    title = "あ" * length
    
    # Act
    response = client.post("/memo/new", data={
        "title": title,
        "body": "本文A"
    })

    # Assert 
    assert response.status_code == status
    with app.app_context():
        assert MemoItem.query.count() == count




# E-11
def test_unknown_url(client):
    response = client.get("/unknown")

    assert response.status_code == 404

# E-08
def test_not_allowed_method(client):
    response = client.post("/")

    assert response.status_code == 405
