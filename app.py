"""Entry point: python app.py"""
import sys

sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__file__), "src"))

from langgraph.checkpoint.memory import InMemorySaver  # noqa: E402

from music_support.config import load_settings  # noqa: E402
from music_support.db import get_engine, verify_database  # noqa: E402
from music_support.graph import build_graph  # noqa: E402
from music_support.llm import build_llm  # noqa: E402
from music_support.memory import PreferenceStore, llm_extractor  # noqa: E402
from music_support.ui import build_app  # noqa: E402


def main() -> int:
    settings = load_settings()
    if not settings.model_name:
        print("MODEL_NAME is not set. Set it in the environment or .env file.")
        return 1
    llm = build_llm(settings)
    try:
        healthy = verify_database(get_engine()).get("healthy")
    except Exception:
        healthy = False
    if not healthy:
        print("Database check failed; cannot start.")
        return 1
    graph = build_graph(llm, InMemorySaver(), PreferenceStore(), llm_extractor(llm))
    build_app(graph).queue().launch(server_port=settings.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
