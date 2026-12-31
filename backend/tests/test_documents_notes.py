import io

from pypdf import PdfWriter

from app.jobs import run_all_jobs


def make_text_pdf(text: str = "Hello Axiomies") -> bytes:
    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 144] /Contents 4 0 R "
        "/Resources << /Font << /F1 5 0 R >> >> >>",
        f"<< /Length {len(('BT /F1 12 Tf 72 100 Td (' + text + ') Tj ET'))} >>\n"
        f"stream\nBT /F1 12 Tf 72 100 Td ({text}) Tj ET\nendstream",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, obj in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n{obj}\nendobj\n".encode()
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%%%EOF\n".encode()
    return bytes(out)


def blank_pdf() -> bytes:
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()


def test_upload_txt_processing_preview_and_delete(api):
    app, client, adapter, headers = api()
    r = client.post(
        "/v1/documents",
        headers=headers,
        files={"file": ("catatan.txt", b"Fotosintesis mengubah cahaya menjadi energi.", "text/plain")},
    )
    assert r.status_code == 201
    doc_id = r.json()["id"]
    assert r.json()["status"] == "queued"

    queued = client.get(f"/v1/documents/{doc_id}", headers=headers).json()
    assert queued["status"] == "queued"

    assert run_all_jobs(app) >= 1
    ready = client.get(f"/v1/documents/{doc_id}", headers=headers).json()
    assert ready["status"] == "ready"
    assert ready["char_count"] > 0 and "Fotosintesis" in ready["text_preview"]

    listed = client.get("/v1/documents", headers=headers).json()
    assert len(listed["items"]) == 1 and listed["items"][0]["id"] == doc_id

    preview = client.post(
        "/v1/context/preview", headers=headers, json={"document_ids": [doc_id]}
    ).json()
    assert preview["fits"] is True
    assert preview["items"][0]["kind"] == "document" and preview["items"][0]["label"] == "catatan.txt"

    keys = [d.object_key for d in app.state.session_factory().query(__import__("app.models", fromlist=["Document"]).Document)]
    assert client.delete(f"/v1/documents/{doc_id}", headers=headers).status_code == 204
    assert client.get(f"/v1/documents/{doc_id}", headers=headers).status_code == 404
    import pytest

    with pytest.raises(FileNotFoundError):
        app.state.store.get(keys[0])


def test_upload_rejects_type_from_content_and_oversize(api):
    app, client, adapter, headers = api()
    r = client.post(
        "/v1/documents",
        headers=headers,
        files={"file": ("fake.pdf", b"<html>not a pdf</html>", "application/pdf")},
    )
    assert r.status_code == 415 and r.json()["code"] == "unsupported_file_type"
    r = client.post(
        "/v1/documents",
        headers=headers,
        files={"file": ("notes.txt", b"\xff\xfe\x00binary", "text/plain")},
    )
    assert r.status_code == 415

    app2, client2, _, headers2 = api(max_upload_bytes=10)
    r = client2.post(
        "/v1/documents",
        headers=headers2,
        files={"file": ("big.txt", b"x" * 50, "text/plain")},
    )
    assert r.status_code == 413 and r.json()["code"] == "file_too_large"


def test_scanned_pdf_fails_and_text_pdf_ready(api):
    app, client, adapter, headers = api()
    r = client.post(
        "/v1/documents",
        headers=headers,
        files={"file": ("scan.pdf", blank_pdf(), "application/pdf")},
    )
    assert r.status_code == 201
    scan_id = r.json()["id"]
    r = client.post(
        "/v1/documents",
        headers=headers,
        files={"file": ("materi.pdf", make_text_pdf(), "application/pdf")},
    )
    assert r.status_code == 201
    text_pdf_id = r.json()["id"]
    run_all_jobs(app)
    failed = client.get(f"/v1/documents/{scan_id}", headers=headers).json()
    assert failed["status"] == "failed" and failed["error"] == "no_text_layer"
    ready = client.get(f"/v1/documents/{text_pdf_id}", headers=headers).json()
    assert ready["status"] == "ready"
    assert "Hello Axiomies" in ready["text_preview"]


def test_notes_crud_search_and_context_mix(api):
    app, client, adapter, headers = api()
    n1 = client.post("/v1/notes", headers=headers, json={"title": "Alpha", "body": "first note body"}).json()
    n2 = client.post("/v1/notes", headers=headers, json={"title": "Beta", "body": "second note body"}).json()
    r = client.get("/v1/notes?q=Alpha", headers=headers).json()
    assert [n["id"] for n in r["items"]] == [n1["id"]]
    r = client.patch(f"/v1/notes/{n1['id']}", headers=headers, json={"body": "updated body"})
    assert r.status_code == 200 and r.json()["body"] == "updated body"
    r = client.get("/v1/notes?q=updated", headers=headers).json()
    assert [n["id"] for n in r["items"]] == [n1["id"]]

    # upload a document, process, and preview mixed context
    doc = client.post(
        "/v1/documents",
        headers=headers,
        files={"file": ("materi.md", b"# Bab 1\nIsi materi", "text/markdown")},
    ).json()
    run_all_jobs(app)
    preview = client.post(
        "/v1/context/preview",
        headers=headers,
        json={"document_ids": [doc["id"]], "note_ids": [n1["id"], n2["id"]]},
    ).json()
    assert [i["kind"] for i in preview["items"]] == ["document", "note", "note"]
    assert preview["items"][0]["label"] == "materi.md"
    assert preview["fits"] is True

    assert client.delete(f"/v1/notes/{n2['id']}", headers=headers).status_code == 204
    remaining = client.get("/v1/notes", headers=headers).json()
    assert [n["id"] for n in remaining["items"]] == [n1["id"]]


def test_document_delete_keeps_study_set_with_unavailable_source(api):
    app, client, adapter, headers = api()
    doc = client.post(
        "/v1/documents",
        headers=headers,
        files={"file": ("materi.txt", b"materi belajar", "text/plain")},
    ).json()
    run_all_jobs(app)
    study_set = client.post("/v1/study-sets", headers=headers, json={"title": "Biologi"}).json()
    src = client.post(
        f"/v1/study-sets/{study_set['id']}/sources",
        headers=headers,
        json={"kind": "document", "ref_id": doc["id"]},
    )
    assert src.status_code == 201
    assert client.delete(f"/v1/documents/{doc['id']}", headers=headers).status_code == 204
    detail = client.get(f"/v1/study-sets/{study_set['id']}", headers=headers).json()
    assert len(detail["sources"]) == 1
    assert detail["sources"][0]["available"] is False
    assert detail["sources"][0]["label"] == "Source no longer available"
