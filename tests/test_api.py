def upload(client, name="sample.txt", content=b"Jon Snow is the son of Lyanna Stark."):
    return client.post("/documents", files={"file": (name, content, "text/plain")})


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "search_engine": True}


def test_upload_txt(client):
    r = upload(client)
    assert r.status_code == 200
    assert r.json()["status"] == "indexed"


def test_upload_same_file_twice_is_unchanged(client):
    upload(client)
    assert upload(client).json()["status"] == "unchanged"


def test_upload_pdf_is_rejected(client):
    assert upload(client, "notes.pdf", b"hello").status_code == 415


def test_upload_empty_file_is_rejected(client):
    assert upload(client, "empty.txt", b"").status_code == 400


def test_chat_returns_answer_and_sources(client):
    doc_id = upload(client).json()["document_id"]
    r = client.post(f"/documents/{doc_id}/chat", json={"question": "Who is Jon Snow's mother?"})
    assert r.status_code == 200
    body = r.json()
    assert body["answer"] == "fake answer"
    assert body["sources"][0]["file_name"] == "sample.txt"


def test_chat_unknown_document_is_404(client):
    r = client.post("/documents/nope/chat", json={"question": "hello there"})
    assert r.status_code == 404


def test_chat_question_too_short_is_422(client):
    doc_id = upload(client).json()["document_id"]
    assert client.post(f"/documents/{doc_id}/chat", json={"question": "hi"}).status_code == 422