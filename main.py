import argparse
import asyncio
import re
import subprocess
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel

import config
from report_generator import extract_mermaid_diagram, generate_daily_report
from scheduler import start_scheduler

console = Console()


def render_mermaid_to_image(mermaid_code: str, output_path: Path, max_retries: int = 3) -> bool:
    from report_generator import clean_mermaid_syntax, generate_fallback_diagram
    
    for attempt in range(max_retries):
        try:
            if attempt > 0:
                console.print(f"[dim]Retry {attempt + 1}/{max_retries} with cleaned syntax...[/dim]")
                mermaid_code = clean_mermaid_syntax(mermaid_code)
            
            mmd_path = output_path.with_suffix(".mmd")
            mmd_path.write_text(mermaid_code)

            result = subprocess.run(
                [
                    "mmdc",
                    "-i",
                    str(mmd_path),
                    "-o",
                    str(output_path),
                    "-t",
                    "neutral",
                    "-s",
                    "2",
                ],
                capture_output=True,
                text=True,
                timeout=60,
            )

            mmd_path.unlink(missing_ok=True)

            if result.returncode == 0 and output_path.exists():
                console.print(f"[dim]Mermaid diagram rendered: {output_path.name}[/dim]")
                return True
            else:
                if attempt < max_retries - 1:
                    console.print(f"[yellow]Mermaid parse error, retrying with cleanup...[/yellow]")
                    continue
                else:
                    console.print(f"[yellow]Mermaid render failed: {result.stderr[:100]}[/yellow]")
                    
        except Exception as e:
            if attempt < max_retries - 1:
                console.print(f"[yellow]Mermaid error: {e}, retrying...[/yellow]")
                mermaid_code = clean_mermaid_syntax(mermaid_code)
                continue
            console.print(f"[yellow]Mermaid error: {e}[/yellow]")
    
    console.print("[yellow]Using fallback diagram...[/yellow]")
    fallback = generate_fallback_diagram()
    return render_mermaid_to_image(fallback, output_path, max_retries=1)


def embed_mermaid_images(md_path: Path) -> Path:
    content = md_path.read_text()

    mermaid_code = extract_mermaid_diagram(content)
    if mermaid_code:
        console.print("[dim]Rendering mermaid diagram...[/dim]")
        img_path = md_path.parent / f"{md_path.stem}_network.png"

        if render_mermaid_to_image(mermaid_code, img_path):
            img_rel = img_path.name
            img_markdown = f"\n![Network Diagram]({img_rel})\n"

            pattern = r"```mermaid\s*[\s\S]*?```"
            content = re.sub(pattern, img_markdown, content)

            md_path.write_text(content)
            console.print("[dim]Embedded diagram in report[/dim]")

    return md_path


def convert_md_to_pdf(md_path: Path) -> Path:
    console.print("[dim] Converting to PDF...[/dim]")

    md_path = embed_mermaid_images(md_path)

    pdf_path = md_path.with_suffix(".pdf")

    try:
        result = subprocess.run(
            [
                "pandoc",
                str(md_path),
                "-o",
                str(pdf_path),
                "--resource-path",
                str(md_path.parent),
            ],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0 and pdf_path.exists():
            console.print(f"[green]PDF saved: {pdf_path}[/green]")
            return pdf_path
        else:
            raise Exception(result.stderr or "Pandoc failed")
    except Exception as e:
        console.print(f"[yellow]Pandoc failed: {e}, trying weasyprint...[/yellow]")
        try:
            import markdown
            from weasyprint import HTML

            html_content = markdown.markdown(md_path.read_text())
            HTML(string=html_content).write_pdf(str(pdf_path))
            console.print(f"[green]PDF saved: {pdf_path}[/green]")
            return pdf_path
        except Exception as e2:
            console.print(f"[red]PDF conversion failed: {e2}[/red]")
            return md_path


async def run_report():
    console.print(
        Panel.fit(
            "[bold cyan]⚓ Maritime News Report Generator[/bold cyan]",
            border_style="cyan",
        )
    )
    console.print()

    try:
        md_path = await generate_daily_report()
        pdf_path = convert_md_to_pdf(md_path)

        console.print(
            Panel.fit(
                f"[bold green]Report generated successfully![/bold green]\n"
                f"Markdown: {md_path.name}\n"
                f"PDF: {pdf_path.name}",
                border_style="green",
            )
        )
    except Exception as e:
        console.print(
            Panel.fit(
                f"[bold red]Error generating report: {e}[/bold red]",
                border_style="red",
            )
        )
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Maritime News Report Generator")
    parser.add_argument(
        "--serve",
        "-s",
        action="store_true",
        help="Run as scheduled service (runs daily at configured time)",
    )
    parser.add_argument(
        "--now", "-n", action="store_true", help="Generate report immediately"
    )

    args = parser.parse_args()

    if args.serve:
        console.print(
            Panel.fit(
                f"[bold cyan]⚓ Maritime News Scheduler[/bold cyan]\n"
                f"Running daily at {config.SCHEDULE_HOUR:02d}:{config.SCHEDULE_MINUTE:02d}",
                border_style="cyan",
            )
        )
        start_scheduler()
        console.print("[dim] Scheduler started. Press Ctrl+C to stop.[/dim]")
        try:
            asyncio.get_event_loop().run_forever()
        except (KeyboardInterrupt, SystemExit):
            console.print("[yellow]Scheduler stopped.[/yellow]")
    elif args.now:
        asyncio.run(run_report())
    else:
        parser.print_help()
        console.print(
            "\n[dim]Use --now to generate a report immediately, or --serve to run the scheduler.[/dim]"
        )


if __name__ == "__main__":
    main()
