import argparse
import asyncio
import sys

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel
from rich.console import Console
from rich.panel import Panel
from uvicorn import run

import config
from converter import convert_md_to_pdf
from report_generator import generate_daily_report
from scheduler import start_scheduler

console = Console()

app = FastAPI(title="Maritime News Reporter")


class ReportResponse(BaseModel):
    md_path: str
    pdf_path: str | None


@app.get("/", response_class=HTMLResponse)
async def index():
    reports = sorted(config.OUTPUT_DIR.glob("*_report.md"), reverse=True)
    report_list = []
    for r in reports[:20]:
        pdf_path = r.with_suffix(".pdf")
        report_list.append({
            "name": r.name,
            "md": r.name,
            "pdf": pdf_path.name if pdf_path.exists() else None,
            "date": r.stat().st_mtime
        })
    html = f"""<!DOCTYPE html>
<html>
<head>
    <title>Maritime News Reporter</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }}
        h1 {{ color: #006994; }}
        .report {{ background: white; padding: 20px; margin: 10px 0; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .report a {{ margin-right: 15px; color: #006994; text-decoration: none; }}
        .report a:hover {{ text-decoration: underline; }}
        .btn {{ background: #006994; color: white; padding: 10px 20px; text-decoration: none; border-radius: 4px; }}
    </style>
</head>
<body>
    <h1>⚓ Maritime News Reporter</h1>
    <p><a class="btn" href="/api/generate">Generate New Report</a></p>
    <h2>Recent Reports</h2>
    {''.join(f'''<div class="report">
        <a href="/reports/{r['md']}">Markdown</a>
        {'<a href="/reports/' + r['pdf'] + '">PDF</a>' if r['pdf'] else ''}
    </div>''' for r in report_list)}
</body>
</html>"""
    return html


@app.get("/reports/{filename}")
async def serve_report(filename: str):
    file_path = config.OUTPUT_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Report not found")
    
    if filename.endswith(".pdf"):
        return FileResponse(file_path, media_type="application/pdf")
    return FileResponse(file_path, media_type="text/markdown")


@app.post("/api/generate")
async def api_generate_report() -> ReportResponse:
    md_path = await generate_daily_report()
    pdf_path = convert_md_to_pdf(md_path)
    return ReportResponse(
        md_path=str(md_path.name),
        pdf_path=str(pdf_path.name) if pdf_path else None
    )


def run_server(host: str = "0.0.0.0", port: int = 8000):
    console.print(
        Panel.fit(
            f"[bold cyan]⚓ Maritime News Server[/bold cyan]\n"
            f"http://{host}:{port}",
            border_style="cyan",
        )
    )
    run(app, host=host, port=port)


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

        pdf_info = f"PDF: {pdf_path.name}" if pdf_path else "PDF: non disponible (installez pandoc)"
        console.print(
            Panel.fit(
                f"[bold green]Report generated successfully![/bold green]\n"
                f"Markdown: {md_path.name}\n"
                f"{pdf_info}",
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
        "--server",
        action="store_true",
        help="Run as HTTP server (serves reports via API and web UI)",
    )
    parser.add_argument(
        "--now", "-n", action="store_true", help="Generate report immediately"
    )
    parser.add_argument(
        "--host", default="0.0.0.0", help="Host for HTTP server (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port", "-p", type=int, default=8000, help="Port for HTTP server (default: 8000)"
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
        try:
            start_scheduler()
        except (KeyboardInterrupt, SystemExit):
            console.print("[yellow]Scheduler stopped.[/yellow]")
    elif args.server:
        run_server(host=args.host, port=args.port)
    elif args.now:
        asyncio.run(run_report())
    else:
        parser.print_help()
        console.print(
            "\n[dim]Use --now to generate a report immediately, --serve to run the scheduler, or --server to run HTTP server.[/dim]"
        )


if __name__ == "__main__":
    main()
