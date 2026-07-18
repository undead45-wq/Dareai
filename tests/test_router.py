from dareai.providers.router import route_task


def test_routes_architecture_to_openai():
    assert route_task("architecture review") == "openai"


def test_routes_debugging_to_deepseek():
    assert route_task("debug this memory leak") == "deepseek"


def test_manual_override_takes_priority():
    assert route_task("write docs", preferred_provider="claude") == "claude"


def test_review_uses_best_available():
    assert route_task("review this pull request") == "best_available"
