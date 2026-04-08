import os
import requests


def _serper_search(query: str, num: int = 8) -> str:
    """Call the Serper API and return a formatted string of results."""
    api_key = os.getenv("Serper_API_KEY") or os.getenv("SERPER_API_KEY")
    if not api_key:
        return f"[Serper API key missing — could not search for: {query}]"

    try:
        response = requests.post(
            "https://google.serper.dev/search",
            headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
            json={"q": query, "num": num},
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as e:
        return f"[Search failed for '{query}': {e}]"

    lines = [f"### Search: {query}"]

    if "answerBox" in data:
        answer = data["answerBox"].get("answer") or data["answerBox"].get("snippet", "")
        if answer:
            lines.append(f"Quick Answer: {answer}")

    for item in data.get("organic", [])[:6]:
        lines.append(
            f"- {item.get('title', '')}\n  {item.get('snippet', '')}\n  {item.get('link', '')}"
        )

    if "knowledgeGraph" in data:
        desc = data["knowledgeGraph"].get("description", "")
        if desc:
            lines.append(f"Overview: {desc}")

    return "\n".join(lines)


def fetch_destination_research(topic: str) -> str:
    """Run several destination-focused searches and return combined results."""
    queries = [
        f"top tourist attractions {topic}",
        f"offbeat hidden gem places to visit {topic}",
        f"best areas to stay in {topic} for tourists",
        f"local transport options {topic} tourist guide",
        f"{topic} entry fees opening hours attractions 2024",
    ]
    sections = [_serper_search(q) for q in queries]
    return "\n\n---\n\n".join(sections)


def fetch_food_research(topic: str) -> str:
    """Run several food-focused searches and return combined results."""
    queries = [
        f"best restaurants {topic} must visit",
        f"street food {topic} local eateries hidden gems",
        f"famous dishes food {topic} is known for",
        f"best food markets food streets {topic}",
        f"Michelin restaurants fine dining {topic}",
    ]
    sections = [_serper_search(q) for q in queries]
    return "\n\n---\n\n".join(sections)


def fetch_budget_research(topic: str) -> str:
    """Run budget and logistics searches and return combined results."""
    queries = [
        f"{topic} travel budget per day cost 2024",
        f"how to reach {topic} flights trains buses",
        f"{topic} visa requirements travel advisory",
        f"money saving tips {topic} travel",
    ]
    sections = [_serper_search(q) for q in queries]
    return "\n\n---\n\n".join(sections)
