import asyncio
from datetime import datetime
from pathlib import Path

from pydantic import BaseModel
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.ollama import OllamaProvider

import config
from scrapers import (
    gcaptain,
    maritime_executive,
    maritime_professional,
    splash247,
    tradewinds,
)
from scrapers.base import Article
from websearch import SearchResult, news_search, web_search


class ReportData(BaseModel):
    scraped_articles: list[Article]
    websearch_results: list[SearchResult]
    source_counts: dict[str, int] = {}


SYSTEM_PROMPT = """You are a maritime industry analyst. Your task is to analyze collected news articles and generate a daily high-impact maritime news report using the template below.

## TEMPLATE STRUCTURE

```
# Maritime News Report - {{DATE}}

## Executive Summary
[2-3 sentence overview of the most important maritime events today]

## Sources Overview
| Source | Articles Found | Type |
|--------|---------------|------|
| [Source Name] | [Count] | Scraper/Websearch |

## Key Highlights (Bullet Points)
- **{{Headline}}**: {{1-sentence impact}}
- **{{Headline}}**: {{1-sentence impact}}
- ...

## Top Stories
### 1. {{Title}}
- **Impact Level**: HIGH | MEDIUM | LOW
- **Source**: {{source name}}
- **Summary**: {{2-3 sentences explaining why this matters}}

### 2. {{Title}}
...

## Network Analysis
```mermaid
graph TD
    A[Maritime Industry] --> B[{{Topic 1}}]
    A --> C[{{Topic 2}}]
    A --> D[{{Topic 3}}]
    B --> B1[{{Related Story}}]
    B --> B2[{{Related Story}}]
    C --> C1[{{Related Story}}]
    D --> D1[{{Related Story}}]
    B1 -.->|impacts| E[{{Region/Company}}]
    C1 -.->|affects| F[{{Market}}]
```
[Create a mermaid graph TD showing relationships between: key topics, companies, regions, and how stories connect]

## Market Outlook
[Brief 2-3 sentence assessment of the overall maritime market situation]
```

## INSTRUCTIONS

1. Review ALL scraped articles AND web search results provided
2. Fill in each section of the template using the collected data
3. For the Network Analysis section:
   - MUST include a valid MERMAID diagram in a code block like this:
   ```
   ```mermaid
   graph TD
       A[Topic1] --> B[Topic2]
       A --> C[Topic3]
       B --> D[Result1]
   ```
   - VERY IMPORTANT: Each line must follow EXACTLY this format: `Label1 --> Label2`
   - Use ONLY: [word] or [two words] for labels - NO special characters inside brackets
   - One arrow per line
   - NO colons, no parentheses, no special characters in labels
   - Example VALID: `A[Oil] --> B[Shipping]`
   - Example INVALID: `A[Oil Market] --(supply)--> B[Shipping]`
4. Select 6-10 highest impact stories for "Top Stories" section
5. Determine impact levels based on: market significance, economic implications, regulatory concerns

## OUTPUT REQUIREMENTS
- Use the exact template structure above
- MUST include a mermaid diagram code block in the Network Analysis section - this is REQUIRED
- The mermaid code must be inside ```mermaid code fences
- Be concise but informative
- Use proper markdown formatting for tables
"""


async def collect_all_news() -> ReportData:
    scraped = []
    source_counts = {}

    console_print("[dim] Scraping maritimeprofessional.com...[/dim]")
    mp_articles = maritime_professional.scrape_maritime_professional()
    scraped.extend(mp_articles)
    source_counts["Maritime Professional"] = len(mp_articles)

    console_print("[dim] Scraping gcaptain.com...[/dim]")
    gc_articles = gcaptain.scrape_gcaptain()
    scraped.extend(gc_articles)
    source_counts["gCaptain"] = len(gc_articles)
    
    console_print("[dim] Scraping tradewinds.com...[/dim]")
    tw_articles = tradewinds.scrape_tradewinds()
    scraped.extend(tw_articles)
    source_counts["TradeWinds"] = len(tw_articles)
    
    console_print("[dim] Scraping splash247.com...[/dim]")
    sp_articles = splash247.scrape_splash247()
    scraped.extend(sp_articles)
    source_counts["Splash247"] = len(sp_articles)

    console_print("[dim] Scraping maritime-executive.com...[/dim]")
    me_articles = maritime_executive.scrape_maritime_executive()
    scraped.extend(me_articles)
    source_counts["Maritime Executive"] = len(me_articles)

    websearch_results = []
    for query in config.WEBSEARCH_QUERIES:
        console_print(f"[dim] Searching: {query}[/dim]")
        websearch_results.extend(web_search(query))
        await asyncio.sleep(0.5)

    source_counts["Web Search"] = len(websearch_results)

    return ReportData(
        scraped_articles=scraped,
        websearch_results=websearch_results,
        source_counts=source_counts,
    )


def format_articles_for_prompt(
    articles: list[Article], source_counts: dict[str, int] | None = None
) -> str:
    output = "SCRAPED MARITIME NEWS:\n"
    for i, a in enumerate(articles[:30], 1):
        output += f"{i}. [{a.source}] {a.title}\n   URL: {a.url}\n\n"

    output += "\nSCRAPER RESULTS BY SOURCE:\n"
    if source_counts:
        for source, count in sorted(source_counts.items(), key=lambda x: -x[1]):
            output += f"- {source}: {count} articles\n"
    else:
        from collections import Counter

        counts = Counter(a.source for a in articles)
        for source, count in counts.items():
            output += f"- {source}: {count} articles\n"
    return output


def format_search_for_prompt(
    results: list[SearchResult], total_count: int | None = None
) -> str:
    output = "WEB SEARCH RESULTS:\n"
    for i, r in enumerate(results[:20], 1):
        date_str = f"[{r.date[:10]}] " if r.date else ""
        output += f"{i}. {date_str}{r.title}\n   URL: {r.url}\n   {r.body[:150]}...\n\n"
    output += f"\nTotal web search results: {total_count or len(results)}\n"
    return output


def extract_mermaid_diagram(report_content: str) -> str | None:
    import re

    pattern = r"```mermaid\n(.*?)```"
    match = re.search(pattern, report_content, re.DOTALL)
    if match:
        diagram = match.group(1).strip()
        diagram = diagram.replace("\\n", "\n")
        return diagram

    pattern2 = r"```mermaid\s*(.*?)\s*```"
    match2 = re.search(pattern2, report_content, re.DOTALL)
    if match2:
        diagram = match2.group(1).strip()
        diagram = diagram.replace("\\n", "\n")
        return diagram
    return None


def clean_mermaid_syntax(diagram: str) -> str:
    import re
    
    diagram = diagram.replace("\\n", "\n")
    diagram = diagram.replace("\\t", " ")
    
    lines = diagram.split("\n")
    valid_lines = []
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        if line.startswith("graph") or line.startswith("flowchart"):
            if "TD" not in line and "LR" not in line and "RL" not in line and "BT" not in line:
                line = "graph TD"
            valid_lines.append(line)
            continue
        
        line = re.sub(r"\*\*([^*]+)\*\*", r"\1", line)
        line = re.sub(r"\*([^*]+)\*", r"\1", line)
        
        if "-->" in line:
            parts = line.split("-->")
            if len(parts) == 2:
                left = parts[0].strip()
                right = parts[1].strip()
                
                left_clean = re.sub(r"[^\w\s]", " ", left).strip()[:20]
                right_clean = re.sub(r"[^\w\s]", " ", right).strip()[:20]
                
                left_clean = re.sub(r"\s+", "", left_clean)
                right_clean = re.sub(r"\s+", "", right_clean)
                
                if not left_clean:
                    left_clean = "Node"
                if not right_clean:
                    right_clean = "Node"
                
                valid_lines.append(f"[{left_clean}] --> [{right_clean}]")
            elif len(parts) > 2:
                valid_lines.append(f"[Topic] --> [Impact]")
                
        elif "-.->" in line:
            parts = line.split("-.->")
            if len(parts) == 2:
                left = re.sub(r"[^\w\s]", " ", parts[0].strip()).strip()[:20]
                right = re.sub(r"[^\w\s]", " ", parts[1].strip()).strip()[:20]
                if left and right:
                    valid_lines.append(f"[{left}] -.-> [{right}]")
    
    if not valid_lines:
        return "graph TD\nA[News] --> B[Topics]"
    
    if not any(l.startswith("graph") or l.startswith("flowchart") for l in valid_lines):
        valid_lines.insert(0, "graph TD")
    
    result = "\n".join(valid_lines)
    
    return result


def generate_fallback_diagram() -> str:
    return """graph TD
    A[Maritime News] --> B[Oil & Gas]
    A --> C[Ports]
    A --> D[Regulations]
    B --> E[Shipping Routes]
    C --> F[Trade]
    D --> G[Compliance]"""


async def generate_report(data: ReportData) -> str:
    model = OpenAIChatModel(
        model_name=config.OLLAMA_MODEL,
        provider=OllamaProvider(base_url=config.OLLAMA_BASE_URL),
    )

    agent = Agent(
        model,
        system_prompt=SYSTEM_PROMPT,
        output_type=str,
    )

    articles_text = format_articles_for_prompt(
        data.scraped_articles, data.source_counts
    )
    search_text = format_search_for_prompt(data.websearch_results)

    current_date = datetime.now().strftime("%B %d, %Y")

    prompt = f"""Date: {current_date}

{articles_text}

{search_text}

Please generate the maritime news report using the template provided. Include a mermaid network diagram showing relationships between key topics, companies, and regions mentioned in the news."""

    result = await agent.run(prompt)
    return result.output


def console_print(msg: str):
    from rich.console import Console

    Console().print(msg)


async def generate_daily_report() -> Path:
    console_print(
        "[bold cyan]Starting daily maritime news report generation...[/bold cyan]"
    )

    data = await collect_all_news()
    console_print(
        f"[dim] Collected {len(data.scraped_articles)} articles and {len(data.websearch_results)} search results[/dim]"
    )

    report_content = await generate_report(data)

    date_str = datetime.now().strftime("%Y-%m-%d")
    md_path = config.OUTPUT_DIR / f"{date_str}_report.md"
    md_path.write_text(report_content)
    console_print(f"[dim] Markdown report saved: {md_path}[/dim]")

    return md_path
