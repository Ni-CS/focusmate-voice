import urllib.parse
import webbrowser

from focusmate_voice.config.settings import DEFAULT_MAX_BROWSER_SEARCHES


def search_web(query: str) -> str:
    encoded_query = urllib.parse.quote_plus(query)
    url = f"https://www.google.com/search?q={encoded_query}"
    webbrowser.open(url)
    return f"Busca aberta: {query}"


def open_searches(queries: list[str], max_searches: int = DEFAULT_MAX_BROWSER_SEARCHES) -> list[str]:
    results = []

    for query in queries[:max_searches]:
        results.append(search_web(query))

    return results