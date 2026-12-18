"""Optional local speech-to-text via faster-whisper. """

import tempfile

_model = None


def available() -> bool:
    try:
        import faster_whisper  # noqa: F401

        return True
    except ImportError:
        return False


def transcribe(audio: bytes, model_name: str) -> str:
    global _model
    if _model is None or _model[0] != model_name:
        from faster_whisper import WhisperModel

        _model = (model_name, WhisperModel(model_name, device="cpu", compute_type="int8"))
    with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tmp:
        tmp.write(audio)
        path = tmp.name
    segments, _ = _model[1].transcribe(path)
    return " ".join(s.text.strip() for s in segments).strip()
