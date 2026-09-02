import httpx
from bs4 import BeautifulSoup
from typing import List, Dict, Any
from duckduckgo_search import DDGS
import urllib.parse


async def web_search(query: str) -> List[Dict[str, str]]:
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
            return [
                {
                    "title": r.get("title", ""),
                    "url": r.get("href", ""),
                    "snippet": r.get("body", "")
                }
                for r in results
            ]
    except Exception as e:
        return [{"error": f"Error performing web search: {str(e)}"}]


async def search_news(query: str) -> List[Dict[str, str]]:
    try:
        with DDGS() as ddgs:
            results = list(ddgs.news(query, max_results=5))
            return [
                {
                    "title": r.get("title", ""),
                    "url": r.get("url", ""),
                    "snippet": r.get("body", ""),
                    "date": r.get("date", ""),
                    "source": r.get("source", "")
                }
                for r in results
            ]
    except Exception as e:
        return [{"error": f"Error performing news search: {str(e)}"}]


async def search_images(query: str) -> List[str]:
    try:
        with DDGS() as ddgs:
            results = list(ddgs.images(query, max_results=5))
            return [r.get("image", "") for r in results if r.get("image")]
    except Exception:
        return []


async def search_videos(query: str) -> List[Dict[str, str]]:
    try:
        with DDGS() as ddgs:
            results = list(ddgs.videos(query, max_results=5))
            return [
                {
                    "title": r.get("title", ""),
                    "url": r.get("content", ""),
                    "description": r.get("description", "")
                }
                for r in results
            ]
    except Exception:
        return []


async def get_webpage_content(url: str) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        async with httpx.AsyncClient(timeout=12.0) as client:
            resp = await client.get(url, headers=headers, follow_redirects=True)

        if resp.status_code != 200:
            return f"Error: Webpage returned HTTP status code {resp.status_code}."

        soup = BeautifulSoup(resp.text, "html.parser")

        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        lines = []
        for element in soup.find_all(["h1", "h2", "h3", "p", "li"]):
            text = element.get_text().strip()
            if text:
                if element.name in ["h1", "h2", "h3"]:
                    lines.append(f"\n## {text}\n")
                elif element.name == "li":
                    lines.append(f"- {text}")
                else:
                    lines.append(text)

        cleaned = "\n".join(lines)
        if len(cleaned) > 20000:
            cleaned = cleaned[:20000] + "\n... [Webpage content truncated for length] ..."

        return cleaned if cleaned.strip() else "Error: Could not extract readable text content from webpage."
    except Exception as e:
        return f"Error loading webpage: {str(e)}"


async def search_wikipedia(query: str) -> Dict[str, Any]:
    search_url = "https://en.wikipedia.org/w/api.php"
    search_params = {
        "action": "opensearch",
        "search": query,
        "limit": 3,
        "namespace": 0,
        "format": "json"
    }
    headers = {"User-Agent": "BOTEDGE-Client/1.0 (contact@botedge.ai)"}
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(search_url, params=search_params, headers=headers)
        if resp.status_code == 200:
            data = resp.json()
            titles = data[1]
            if titles:
                first_title = titles[0]
                summary_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(first_title)}"
                async with httpx.AsyncClient(timeout=10.0) as client:
                    summary_resp = await client.get(summary_url, headers=headers)
                if summary_resp.status_code == 200:
                    s_data = summary_resp.json()
                    return {
                        "title": s_data.get("title"),
                        "description": s_data.get("description"),
                        "summary": s_data.get("extract"),
                        "url": s_data.get("content_urls", {}).get("desktop", {}).get("page"),
                        "provider": "wikipedia"
                    }
        return {"error": f"No Wikipedia results found for '{query}'."}
    except Exception as e:
        return {"error": f"Wikipedia search failed: {str(e)}"}


async def search_github(query: str, sort: str = "stars", order: str = "desc") -> List[Dict[str, Any]]:
    url = "https://api.github.com/search/repositories"
    params = {
        "q": query,
        "sort": sort,
        "order": order,
        "per_page": 5
    }
    headers = {
        "User-Agent": "BOTEDGE-MCP-Client/1.0",
        "Accept": "application/vnd.github.v3+json"
    }
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, params=params, headers=headers)
        if resp.status_code == 200:
            data = resp.json()
            repos = []
            for item in data.get("items", []):
                repos.append({
                    "name": item.get("full_name"),
                    "description": item.get("description"),
                    "url": item.get("html_url"),
                    "stars": item.get("stargazers_count"),
                    "forks": item.get("forks_count"),
                    "language": item.get("language")
                })
            return repos
        return [{"error": f"GitHub search failed with status {resp.status_code}."}]
    except Exception as e:
        return [{"error": f"GitHub search failed: {str(e)}"}]
