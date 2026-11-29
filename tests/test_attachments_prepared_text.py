"""Items the backend already converted: a non-image file arrives as ``text`` and is used as is.

The backend converts each upload once (PDF, Word, spreadsheet, text) and sends the text instead of
bytes, so the runner must not re-parse it. Images keep their bytes and the native/describe path.
"""
from quest_ai_runner.intelligence.mind.context_intake.attachments import prepare_attachments


class TextOnlyProvider:
    """A text-only answering provider. It must never be asked to describe a converted file."""

    supports_native_images = False

    def __init__(self):
        self.answer_calls = []

    def answer(self, messages, *, model, system=None):
        self.answer_calls.append(messages)
        return "described"

    def list_models(self):
        return ["claude-haiku-4-5"]


def test_converted_text_is_used_as_is_with_a_file_label():
    item = {"filename": "plan.pdf", "mime_type": "application/pdf", "kind": "file",
            "size": 2048, "text": "Phase 1: research the market.\nPhase 2: build."}
    out = prepare_attachments([item], model="claude-haiku-4-5", provider=TextOnlyProvider())
    assert len(out.items) == 1
    prepared = out.items[0]
    assert prepared.error is None
    assert prepared.text == ("FILE: plan.pdf (application/pdf, 2 KB)\n"
                             "Phase 1: research the market.\nPhase 2: build.")
    assert "--- ATTACHMENTS (1) ---" in out.text_context
    assert "Phase 2: build." in out.text_context


def test_converted_text_is_not_reparsed_from_bytes():
    # Bytes that would parse as a PDF/DOCX are ignored when the converted text is present.
    item = {"filename": "report.docx", "kind": "file", "size": 10, "text": "the converted words",
            "data": b"PK\x03\x04 not really a docx"}
    out = prepare_attachments([item], model="claude-haiku-4-5", provider=TextOnlyProvider())
    assert "the converted words" in out.items[0].text
    assert "not extractable" not in out.items[0].text


def test_empty_converted_text_is_not_reported_as_empty_bytes():
    # A file with no readable text still carries its note as text; it is not "empty (no content)".
    item = {"filename": "scan.pdf", "kind": "file", "size": 4096,
            "text": "scan.pdf: no text layer (a scanned PDF has no text to read)"}
    out = prepare_attachments([item], model="claude-haiku-4-5", provider=TextOnlyProvider())
    assert "no text layer" in out.items[0].text
    assert "empty" not in out.items[0].text


def test_image_bytes_still_take_the_native_or_describe_path():
    image = {"filename": "pic.png", "mime_type": "image/png", "kind": "image",
             "data": b"\x89PNG\r\n\x1a\n fake"}
    out = prepare_attachments([image], model="claude-sonnet-4-6", provider=TextOnlyProvider())
    assert out.items[0].native_block is not None or "IMAGE" in out.items[0].text


def test_mixed_batch_keeps_order_for_converted_text_and_images():
    text_item = {"filename": "notes.txt", "kind": "file", "size": 5, "text": "first"}
    image = {"filename": "pic.png", "mime_type": "image/png", "kind": "image",
             "data": b"\x89PNG\r\n\x1a\n fake"}
    out = prepare_attachments([text_item, image], model="claude-haiku-4-5", provider=TextOnlyProvider())
    assert [p.filename for p in out.items] == ["notes.txt", "pic.png"]
    assert out.items[0].text.endswith("first")
