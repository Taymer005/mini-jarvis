"""Optional local speech-to-text via faster-whisper. Returns None when unavailable."""

import io
import tempfile

import llm

_model = None


def _load():
    global _model
    if _model is None:
        from faster_whisper import WhisperModel

        _model = WhisperModel(llm.WHISPER_MODEL, device="cpu", compute_type="int8")
    return _model


def available() -> bool:
    try:
        import faster_whisper  # noqa: F401

        return True
    except ImportError:
        return False


def transcribe(audio: bytes) -> str:
    model = _load()
    with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tmp:
        tmp.write(audio)
        path = tmp.name
    segments, _ = model.transcribe(path)
    return " ".join(s.text.strip() for s in segments).strip()
