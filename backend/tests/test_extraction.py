from app.services import extraction_service


def test_pdf_text_has_no_nul_characters(monkeypatch):
    class FakePage:
        def get_text(self, _kind):
            return "GPU\x00 search"

    class FakePdf(list):
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

    monkeypatch.setattr(
        extraction_service.fitz, "open", lambda _path: FakePdf([FakePage()])
    )

    text = extraction_service.extract_text_from_pdf("article.pdf")

    assert "GPU search" in text
    assert "\x00" not in text
