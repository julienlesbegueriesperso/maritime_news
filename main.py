from ddgs import DDGS
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.ollama import OllamaProvider
from pydantic_ai.tools import Tool


def web_search(query: str, news_only: bool = False) -> str:
    """Search the web for information.
    
    Args:
        query: The search query
        news_only: If True, search for latest news only
    """
    print(f"Searching for: {query} (news_only={news_only})")
    
    if news_only:
        results = DDGS().news(query, max_results=5)
    else:
        results = DDGS().text(query, max_results=5)
    
    if not results:
        return "No results found."

    output = "Search results:\n"
    for i, r in enumerate(results, 1):
        date = r.get('date', '')
        if date:
            output += f"{i}. [{date[:10]}] {r.get('title', 'N/A')}\n"
        else:
            output += f"{i}. {r.get('title', 'N/A')}\n"
        output += f"   {r.get('href', 'N/A')}\n"
        body = r.get('body', r.get('snippet', ''))
        if body:
            output += f"   {body[:200]}...\n\n"
    
    print(f"Found {len(results)} results.")
    return output


def main():
    model = OpenAIChatModel(
        model_name="lfm2.5-thinking",
        provider=OllamaProvider(base_url="http://localhost:11434/v1"),
    )

    agent = Agent(
        model,
        system_prompt="You are a helpful AI assistant. Use the web_search tool when you need current information from the web.",
        tools=[Tool(web_search)],
    )

    print("Chat with lfm2.5-thinking (type 'quit' to exit)\n")
    while True:
        user_input = input("You: ")
        if user_input.lower() in ("quit", "exit"):
            break
        result = agent.run_sync(user_input)
        print(f"Agent: {result.output}\n")


if __name__ == "__main__":
    main()
