"""Tests for CLI."""

from click.testing import CliRunner
from mineru_book_skill.cli import main


def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(main, ["--help"])
    assert result.exit_code == 0
    assert "mineru-book-skill" in result.output


def test_build_help():
    runner = CliRunner()
    result = runner.invoke(main, ["build", "--help"])
    assert result.exit_code == 0
    assert "PDF_PATH" in result.output


def test_query_help():
    runner = CliRunner()
    result = runner.invoke(main, ["query", "--help"])
    assert result.exit_code == 0
    assert "--interactive" in result.output


def test_config_check():
    runner = CliRunner()
    result = runner.invoke(main, ["config", "--check"])
    assert result.exit_code == 0


def test_build_nonexistent_pdf():
    runner = CliRunner()
    result = runner.invoke(main, ["build", "nonexistent.pdf"])
    assert result.exit_code != 0
