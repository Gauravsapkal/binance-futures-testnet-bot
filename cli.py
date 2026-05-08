"""Command-line interface for the Binance Futures Testnet trading bot."""

from __future__ import annotations

from typing import Any
import logging

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.syntax import Syntax
from rich import box

from bot import __version__
from bot.client import BinanceFuturesClient
from bot.config import Settings
from bot.exceptions import (
    AuthenticationError,
    BinanceClientError,
    ConfigurationError,
    NetworkError,
    OrderPlacementError,
    TradingBotError,
    ValidationError,
)
from bot.logging_config import configure_logging
from bot.orders import OrderRequest, OrderService
from bot.utils import ASCII_BANNER, compact_response, mask_secret


app = typer.Typer(
    add_completion=False,
    help="Professional CLI trading bot for Binance USDT-M Futures Testnet.",
)
console = Console()
logger = logging.getLogger(__name__)


def _bootstrap(verbose: bool) -> Settings:
    settings = Settings.from_env()
    configure_logging(settings.log_file, settings.log_level, verbose=verbose)
    logger.debug("Application bootstrapped with settings: %s", settings)
    return settings


def _print_banner() -> None:
    console.print(f"[bold cyan]{ASCII_BANNER}[/bold cyan]")
    console.print(f"[dim]Binance Futures Testnet Trading Bot v{__version__}[/dim]\n")


def _render_order_summary(order: OrderRequest, dry_run: bool) -> None:
    table = Table(title="Order Summary", box=box.SIMPLE_HEAVY, show_lines=False)
    table.add_column("Field", style="bold cyan")
    table.add_column("Value", style="white")
    table.add_row("Symbol", order.symbol)
    table.add_row("Side", order.side)
    table.add_row("Type", order.order_type)
    table.add_row("Quantity", str(order.quantity))
    table.add_row("Price", str(order.price) if order.price is not None else "-")
    table.add_row("Stop Price", str(order.stop_price) if order.stop_price is not None else "-")
    table.add_row("Mode", "DRY RUN" if dry_run else "LIVE TESTNET")
    console.print(table)


def _render_response(response: dict[str, Any]) -> None:
    table = Table(title="Response Details", box=box.SIMPLE_HEAVY)
    table.add_column("Key", style="bold green")
    table.add_column("Value", overflow="fold")

    for key, value in compact_response(response).items() or response.items():
        table.add_row(str(key), str(value))

    console.print(table)


def _render_error(title: str, message: str) -> None:
    console.print(Panel.fit(message, title=title, border_style="red", style="bold red"))


def _execute_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None,
    stop_price: str | None,
    dry_run: bool,
    verbose: bool,
) -> None:
    """Shared order flow used by root options and the `order` subcommand."""

    try:
        settings = _bootstrap(verbose)
        _print_banner()

        client = None
        if not dry_run:
            settings.validate_credentials()
            client = BinanceFuturesClient(settings)

        service = OrderService(client)
        order = service.build_order(symbol, side, order_type, quantity, price, stop_price)
        _render_order_summary(order, dry_run=dry_run)

        response = service.place_order(order, dry_run=dry_run)
        _render_response(response)
        console.print(Panel.fit("Order completed successfully.", border_style="green", style="bold green"))
    except ValidationError as exc:
        logger.warning("Validation failure: %s", exc)
        _render_error("Validation Error", str(exc))
        raise typer.Exit(code=2)
    except ConfigurationError as exc:
        logger.error("Configuration failure: %s", exc)
        _render_error("Configuration Error", str(exc))
        raise typer.Exit(code=3)
    except AuthenticationError as exc:
        logger.error("Authentication failure: %s", exc)
        _render_error("Authentication Error", str(exc))
        raise typer.Exit(code=4)
    except NetworkError as exc:
        logger.error("Network failure: %s", exc)
        _render_error("Network Error", str(exc))
        raise typer.Exit(code=5)
    except (BinanceClientError, OrderPlacementError) as exc:
        logger.error("Order failure: %s", exc)
        _render_error("Order Error", str(exc))
        raise typer.Exit(code=6)
    except TradingBotError as exc:
        logger.error("Trading bot failure: %s", exc)
        _render_error("Trading Bot Error", str(exc))
        raise typer.Exit(code=1)


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    version: bool = typer.Option(False, "--version", help="Show bot version and exit."),
    symbol: str | None = typer.Option(None, "--symbol", "-s", help="USDT-M Futures symbol, for example BTCUSDT."),
    side: str | None = typer.Option(None, "--side", help="BUY or SELL."),
    order_type: str | None = typer.Option(None, "--type", "-t", help="MARKET, LIMIT, or STOP_LIMIT."),
    quantity: str | None = typer.Option(None, "--quantity", "-q", help="Order quantity. Must be greater than zero."),
    price: str | None = typer.Option(None, "--price", "-p", help="Limit price. Required for LIMIT and STOP_LIMIT."),
    stop_price: str | None = typer.Option(None, "--stop-price", help="Trigger price for STOP_LIMIT."),
    dry_run: bool = typer.Option(False, "--dry-run", help="Validate and display payload without sending an order."),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose console logs."),
) -> None:
    """Run commands for Binance Futures Testnet trading.

    Direct order style is supported:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
    """

    if version:
        console.print(f"trading-bot {__version__}")
        raise typer.Exit()
    if ctx.invoked_subcommand is None:
        provided = [symbol, side, order_type, quantity]
        if any(value is not None for value in provided):
            if not all(provided):
                _render_error(
                    "Missing Options",
                    "Direct order mode requires --symbol, --side, --type, and --quantity.",
                )
                raise typer.Exit(code=2)
            _execute_order(
                symbol=symbol or "",
                side=side or "",
                order_type=order_type or "",
                quantity=quantity or "",
                price=price,
                stop_price=stop_price,
                dry_run=dry_run,
                verbose=verbose,
            )
            raise typer.Exit()
        console.print(ctx.get_help())
        raise typer.Exit()


@app.command("order")
def place_order(
    symbol: str = typer.Option(..., "--symbol", "-s", help="USDT-M Futures symbol, for example BTCUSDT."),
    side: str = typer.Option(..., "--side", help="BUY or SELL."),
    order_type: str = typer.Option(..., "--type", "-t", help="MARKET, LIMIT, or STOP_LIMIT."),
    quantity: str = typer.Option(..., "--quantity", "-q", help="Order quantity. Must be greater than zero."),
    price: str | None = typer.Option(None, "--price", "-p", help="Limit price. Required for LIMIT and STOP_LIMIT."),
    stop_price: str | None = typer.Option(None, "--stop-price", help="Trigger price for STOP_LIMIT."),
    dry_run: bool = typer.Option(False, "--dry-run", help="Validate and display payload without sending an order."),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose console logs."),
) -> None:
    """Validate and place a Futures Testnet order."""

    _execute_order(symbol, side, order_type, quantity, price, stop_price, dry_run, verbose)


@app.command("health")
def health_check(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose console logs."),
) -> None:
    """Run startup, credential, and Binance Testnet connectivity checks."""

    try:
        settings = _bootstrap(verbose)
        _print_banner()

        table = Table(title="Startup Validation", box=box.SIMPLE_HEAVY)
        table.add_column("Check", style="bold cyan")
        table.add_column("Status", style="bold")
        table.add_column("Details")
        table.add_row("Environment", "PASS", ".env loaded")
        table.add_row("API Key", "PASS" if settings.api_key else "FAIL", mask_secret(settings.api_key))
        table.add_row("API Secret", "PASS" if settings.api_secret else "FAIL", mask_secret(settings.api_secret))
        table.add_row("Log File", "PASS", str(settings.log_file))

        settings.validate_credentials()
        client = BinanceFuturesClient(settings)
        client.ping()
        account = client.account_status()
        table.add_row("Binance Testnet", "PASS", "Ping and account status succeeded")
        table.add_row("Account Mode", "PASS", str(account.get("multiAssetsMargin", "available")))
        console.print(table)
        console.print(Panel.fit("Health check passed.", border_style="green", style="bold green"))
    except TradingBotError as exc:
        logger.error("Health check failed: %s", exc)
        _render_error("Health Check Failed", str(exc))
        raise typer.Exit(code=1)


@app.command("payload")
def show_payload(
    symbol: str = typer.Option(..., "--symbol", "-s", help="USDT-M Futures symbol."),
    side: str = typer.Option(..., "--side", help="BUY or SELL."),
    order_type: str = typer.Option(..., "--type", "-t", help="MARKET, LIMIT, or STOP_LIMIT."),
    quantity: str = typer.Option(..., "--quantity", "-q", help="Order quantity."),
    price: str | None = typer.Option(None, "--price", "-p", help="Limit price."),
    stop_price: str | None = typer.Option(None, "--stop-price", help="Trigger price for STOP_LIMIT."),
) -> None:
    """Print the Binance API payload without loading credentials."""

    configure_logging(Settings.from_env().log_file, "INFO", verbose=False)
    try:
        order = OrderService().build_order(symbol, side, order_type, quantity, price, stop_price)
        payload = order.to_payload()
        syntax = Syntax(str(payload), "python", theme="monokai", word_wrap=True)
        console.print(Panel(syntax, title="Binance Payload", border_style="cyan"))
    except TradingBotError as exc:
        logger.warning("Payload generation failed: %s", exc)
        _render_error("Payload Error", str(exc))
        raise typer.Exit(code=2)


if __name__ == "__main__":
    app()
