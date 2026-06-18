import requests
import urllib.parse

def clean_title(title):
    """Normalize title for Wikipedia API URL."""
    return urllib.parse.quote(title.strip())

def get_wikipedia_summary(title):
    """
    Fetch the summary of a Wikipedia page using the REST API.
    Returns a dictionary with 'summary', 'url', and 'thumbnail' if successful,
    or None if not found/error.
    """
    cleaned = clean_title(title)
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{cleaned}"
    headers = {
        'User-Agent': 'TourismAnalyzerApp/1.0 (contact: support@example.com)'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code == 200:
            data = response.json()
            return {
                "title": data.get("title", title),
                "summary": data.get("extract", "No description available."),
                "url": data.get("content_urls", {}).get("desktop", {}).get("page", f"https://en.wikipedia.org/wiki/{cleaned}"),
                "thumbnail": data.get("thumbnail", {}).get("source", None)
            }
        elif response.status_code == 404:
            # Try searching for the page name first
            return search_and_get_summary(title)
    except Exception as e:
        print(f"Error fetching Wikipedia summary for '{title}': {e}")
    return None

def search_and_get_summary(query):
    """Search Wikipedia for closest match and fetch summary for first result."""
    search_url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "format": "json",
        "utf8": 1,
        "srlimit": 1
    }
    headers = {
        'User-Agent': 'TourismAnalyzerApp/1.0 (contact: support@example.com)'
    }
    try:
        response = requests.get(search_url, params=params, headers=headers, timeout=5)
        if response.status_code == 200:
            results = response.json().get("query", {}).get("search", [])
            if results:
                first_title = results[0]["title"]
                # Fetch summary for the matched title
                return get_wikipedia_summary(first_title)
    except Exception as e:
        print(f"Error searching Wikipedia for '{query}': {e}")
    return None

if __name__ == "__main__":
    # Test Wikipedia API
    print(get_wikipedia_summary("Eiffel Tower"))
    print(get_wikipedia_summary("Paris"))
