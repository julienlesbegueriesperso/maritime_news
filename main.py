import asyncio

import requests
from bs4 import BeautifulSoup
from ddgs import DDGS
from ddgs.exceptions import DDGSException
from pydantic_ai import Agent
from pydantic_ai.messages import ModelMessage
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.ollama import OllamaProvider
from pydantic_ai.tools import Tool
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.rule import Rule
from rich.theme import Theme

custom_theme = Theme(
    {
        "info": "cyan",
        "warning": "yellow",
        "error": "red bold",
        "user": "bold green",
        "agent": "bold blue",
    }
)
console = Console(theme=custom_theme)


def scrape_maritime_news() -> str:
    """Scrape the latest maritime news."""
    console.print("[dim]🌐 Scraping maritimeprofessional.com...[/dim]")

    try:
        response = requests.get("https://www.maritimeprofessional.com/", timeout=15)
        response.raise_for_status()
    except Exception as e:
        return f"Error fetching page: {e}"

    soup = BeautifulSoup(response.text, "html.parser")
    output = "Latest Maritime News from maritimeprofessional.com:\n\n"

    slides = soup.select(".slide")
    articles = []

    for slide in slides[:5]:
        link = slide.get("href", "")
        title_elem = slide.select_one("h3")
        title = title_elem.get_text(strip=True) if title_elem else ""
        if title and link:
            articles.append({"title": title, "url": link})

    snippets = soup.select(".snippet-flex")[:10]
    for snippet in snippets:
        link_elem = snippet.get("href", "")
        if link_elem and not str(link_elem).startswith("http"):
            link_elem = "https://www.maritimeprofessional.com" + str(link_elem)
        title_elem = snippet.select_one("h3")
        title = title_elem.get_text(strip=True) if title_elem else ""
        if title and link_elem and title not in [a["title"] for a in articles]:
            articles.append({"title": title, "url": link_elem})

    if not articles:
        return "No articles found."

    for i, article in enumerate(articles[:10], 1):
        output += f"{i}. {article['title']}\n"
        output += f"   {article['url']}\n\n"

    console.print(f"[dim]✓ Found {len(articles)} articles[/dim]")
    console.print(f"output: {output}")
    return output


def web_search(query: str, news_only: bool = False) -> str:
    """Search the web for global information."""
    console.print(f"[dim]🔍 Searching: {query}[/dim]")

    try:
        if news_only:
            results = DDGS().news(query, max_results=5)
        else:
            results = DDGS().text(query, max_results=5)
    except DDGSException:
        console.print("[dim]✗ No results found[/dim]")
        return "No results found."

    output = "Search results:\n"
    for i, r in enumerate(results, 1):
        date = r.get("date", "")
        if date:
            output += f"{i}. [{date[:10]}] {r.get('title', 'N/A')}\n"
        else:
            output += f"{i}. {r.get('title', 'N/A')}\n"
        output += f"   {r.get('href', 'N/A')}\n"
        body = r.get("body", r.get("snippet", ""))
        if body:
            output += f"   {body[:200]}...\n\n"

    console.print(f"[dim]✓ Found {len(results)} results[/dim]")
    return output


async def main():
    console.print(
        Panel.fit(
            "[bold cyan]⚓ Maritime AI Assistant[/bold cyan]\n"
            "[dim]Powered by lfm2.5-thinking (Ollama)[/dim]",
            border_style="cyan",
        )
    )
    console.print()

    model = OpenAIChatModel(
        model_name="lfm2.5-thinking",
        provider=OllamaProvider(base_url="http://localhost:11434/v1"),
    )

    agent = Agent(
        model,
        system_prompt="""You are a helpful AI assistant with access to maritime industry information.

Tools available:
- web_search: Search the web for general information
- scrape_maritime_news: Get the latest maritime transport news from maritimeprofessional.com

Use scrape_maritime_news when the user asks about maritime transport news, shipping industry updates, port news, or any maritime-related current events.
Use web_search for general queries.

Privilege scrape_maritime_news over web_search for maritime-related queries.
""",
        tools=[Tool(web_search), Tool(scrape_maritime_news)],
    )

    messages: list[ModelMessage] = []

    while True:
        user_input = Prompt.ask("[bold green]You[/bold green]")
        if user_input.lower() in ("quit", "exit", "q"):
            console.print("[warning]Goodbye! 👋[/warning]")
            break

        console.print(Rule(style="dim"))
        console.print(f"[bold green]> {user_input}[/bold green]")
        console.print()

        console.print("[bold blue]Agent:[/bold blue] ", end="")

        async with agent.run_stream(user_input, message_history=messages) as run:
            async for chunk in run.stream_text(delta=True):
                console.print(chunk, end="")
            messages = run.all_messages()

        console.print()
        console.print()


if __name__ == "__main__":
    asyncio.run(main())
