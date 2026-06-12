"""CLI for mineru-book-skill."""

import os
import sys
import click
from . import __version__


@click.group()
@click.version_option(version=__version__, prog_name="mineru-book-skill")
def main():
    """mineru-book-skill — Turn PDFs into structured knowledge bases for LLM querying."""
    pass


@main.command()
@click.argument("pdf_path", type=click.Path(exists=True))
@click.option("--book-name", "-n", default=None, help="Custom book name (default: PDF filename)")
@click.option("--output-dir", "-o", default=None, help="Output directory root (default: $MINERU_BOOK_DATA_DIR or ./data/)")
@click.option("--book-title", default="", help="Book title override")
@click.option("--book-author", default="", help="Book author override")
@click.option("--max-pages", default=200, type=int, help="Max pages per MinerU chunk")
@click.option("--skip-export", is_flag=True, help="Skip the KB export step (TOC.md + sections/)")
@click.option("--keep-chunks", is_flag=True, help="Keep intermediate PDF chunks")
@click.option("--verbose/--quiet", default=True, help="Verbose output")
def build(pdf_path, book_name, output_dir, book_title, book_author, max_pages, skip_export, keep_chunks, verbose):
    """Build a structured knowledge base from a PDF.

    PDF_PATH: Path to the PDF file to process.
    """
    from .build import build as do_build

    try:
        result = do_build(
            pdf_path=pdf_path,
            book_name=book_name,
            output_dir=output_dir,
            book_title=book_title,
            book_author=book_author,
            max_pages=max_pages,
            skip_export=skip_export,
            keep_chunks=keep_chunks,
            verbose=verbose,
        )
        click.echo(f"\nDone. KB available at: {result.get('kb_path', 'N/A')}")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@main.command()
@click.option("--book", "-b", default=None, help="Path to structured.json or book name in data dir")
@click.option("--list", "list_books", is_flag=True, help="List available books")
@click.option("--interactive", "-i", is_flag=True, help="Interactive Q&A session")
@click.option("--question", "-q", default=None, help="Single question (non-interactive)")
@click.option("--top-k", default=3, type=int, help="Number of relevant chapters to retrieve")
def query(book, list_books, interactive, question, top_k):
    """Query a built knowledge base with two-stage retrieval.

    First pass: match chapters via TOC + summaries.
    Second pass: read full relevant chapters and answer.
    """
    from .kb_storage import list_books as lb
    from .query import interactive_query, query_book
    from .config import DATA_DIR

    if list_books:
        books = lb(DATA_DIR)
        if not books:
            click.echo("No books found. Build one first with: mineru-book-skill build <pdf>")
            return
        click.echo("Available books:")
        for b in books:
            click.echo(f"  [{b['doc_id']}] {b['title']} ({b['chapters']} sections)")
        return

    # Resolve book path
    if book is None:
        books = lb(DATA_DIR)
        if len(books) == 1:
            book = books[0]["path"]
        elif len(books) > 1:
            click.echo("Multiple books available. Use --book to specify one, or --list to see options.")
            return
        else:
            click.echo("No books found. Build one first with: mineru-book-skill build <pdf>")
            return

    if interactive:
        interactive_query(book)
    elif question:
        try:
            result = query_book(question, book, top_k=top_k)
            click.echo(f"\n{'─' * 60}")
            click.echo(result["answer"])
            click.echo(f"\n{'─' * 60}")
            click.echo(f"Relevant sections: {[s['chapter_id'] + ' ' + s['title'] for s in result['relevant_sections']]}")
        except Exception as e:
            click.echo(f"Error: {e}", err=True)
            sys.exit(1)
    else:
        interactive_query(book)


@main.command()
@click.option("--show", "show_config", is_flag=True, help="Show current configuration")
@click.option("--check", "check_config", is_flag=True, help="Check prerequisites")
def config(show_config, check_config):
    """Show or check configuration."""
    if show_config:
        from . import config as cfg
        click.echo("=== Configuration ===")
        for key in sorted(dir(cfg)):
            if key.isupper() and not key.startswith("_"):
                val = getattr(cfg, key)
                if "KEY" in key or "TOKEN" in key:
                    display = val[:8] + "***" if val else "(NOT SET)"
                else:
                    display = str(val)
                click.echo(f"  {key}: {display}")

    if check_config:
        import importlib
        issues = []

        try:
            importlib.import_module("mineru")
        except ImportError:
            issues.append("mineru-open-sdk not installed")

        try:
            importlib.import_module("openai")
        except ImportError:
            issues.append("openai not installed")

        try:
            importlib.import_module("pypdf")
        except ImportError:
            issues.append("pypdf not installed")

        for env_var in ["MINERU_API_TOKEN", "LLM_API_KEY"]:
            if not os.environ.get(env_var):
                issues.append(f"{env_var} not set")

        if issues:
            click.echo("Issues found:")
            for i in issues:
                click.echo(f"  - {i}")
        else:
            click.echo("All prerequisites satisfied.")
