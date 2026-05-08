# Binance Futures Testnet Trading Bot

A production-style Python CLI trading bot for the Binance USDT-M Futures Testnet. It supports MARKET, LIMIT, and STOP-LIMIT orders with clean architecture, typed validation, Rich terminal output, rotating logs, tests, Docker support, and a recruiter-friendly repository structure.

> Suggested GitHub repo name: `binance-futures-testnet-cli-bot`

## Features

- MARKET and LIMIT orders for BUY and SELL.
- Bonus STOP-LIMIT order support using Binance Futures `STOP` order payloads.
- Typer CLI with direct command style and subcommands.
- Rich tables, panels, banner, success and error messages.
- Strong validation for symbol, side, order type, quantity, price, and stop price.
- Dedicated Binance API client layer using `python-binance`.
- Clean exception hierarchy for validation, configuration, authentication, network, and API errors.
- Rotating file logging with timestamps for requests, responses, errors, and validation failures.
- `.env` based secret management. No hardcoded credentials.
- Dry-run mode, verbose mode, startup health check, Docker, docker compose, and pytest tests.

## Architecture

```text
bot/config.py          Loads environment-based settings.
bot/client.py          Wraps python-binance Futures Testnet API calls.
bot/orders.py          Owns order models, payload creation, and order service flow.
bot/validators.py      Validates and normalizes all user inputs.
bot/exceptions.py      Defines the project exception hierarchy.
bot/logging_config.py  Configures Rich console logs and RotatingFileHandler.
bot/utils.py           Shared formatting and presentation helpers.
cli.py                 Typer/Rich command-line presentation layer.
tests/                 Unit tests for validation and order payload behavior.
```

The CLI does presentation only. Validation and order creation live in reusable modules, while Binance communication is isolated behind `BinanceFuturesClient`. This keeps the code easy to test, extend, and discuss in interviews.

## Setup

Requirements:

- Python 3.10 or newer
- Binance Futures Testnet API key and secret
- Docker Desktop, optional

Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create your local environment file:

```bash
copy .env.example .env
```

Edit `.env`:

```env
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
BINANCE_FUTURES_TESTNET_URL=https://testnet.binancefuture.com/fapi
REQUEST_TIMEOUT_SECONDS=15
LOG_LEVEL=INFO
LOG_FILE=logs/trading_bot.log
```

## Binance Testnet Setup

1. Open the Binance Futures Testnet website.
2. Create or log in to a testnet account.
3. Generate API credentials for USDT-M Futures Testnet.
4. Add the key and secret to `.env`.
5. Never commit `.env` to GitHub.

## CLI Usage

Direct assignment-compatible style:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 95000
```

Explicit subcommand style:

```bash
python cli.py order --symbol ETHUSDT --side BUY --type MARKET --quantity 0.05
python cli.py order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 95000
python cli.py order --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.01 --price 94000 --stop-price 94500
```

Dry run without sending an order:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01 --dry-run
```

Health check:

```bash
python cli.py health
```

Show generated Binance payload:

```bash
python cli.py payload --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 95000
```

Verbose logging:

```bash
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01 --verbose
```

## Docker Usage

Build and run a safe dry-run example:

```bash
docker compose up --build
```

Run a custom command:

```bash
docker compose run --rm trading-bot python cli.py health
docker compose run --rm trading-bot python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01 --dry-run
```

For live testnet orders, create `.env` first and remove `--dry-run` from your command.

## Output

The terminal shows:

- ASCII startup banner.
- Order Summary table.
- Response Details table.
- Green success panel or red error panel.

Sample screenshot descriptions for `screenshots/`:

- `market-order-success.png`: MARKET BUY dry-run showing banner, summary table, simulated response, and success panel.
- `limit-order-success.png`: LIMIT SELL order showing price, GTC time-in-force, response table, and success panel.
- `validation-error.png`: Invalid quantity or missing price displayed in a red Rich error panel.
- `health-check.png`: Startup validation table with environment, credential, log file, and Binance connectivity checks.

## Logs

Runtime logs write to `logs/trading_bot.log` with rotation:

- request payloads
- API responses
- validation failures
- Binance API errors
- authentication failures
- network and timeout failures

Sample logs are included:

- `sample_logs/market_order.log`
- `sample_logs/limit_order.log`

## Testing

```bash
pytest
```

The tests cover:

- Symbol, side, order type, quantity, price, and stop-price validation.
- MARKET, LIMIT, and STOP-LIMIT payload creation.
- Dry-run behavior.
- Service interaction with a fake order client.

## Security Notes

- API keys are loaded from `.env`.
- `.env` is ignored by Git.
- Use Binance Futures Testnet credentials only.
- Do not paste real production exchange keys into this project.
- Prefer read/trade-scoped testnet keys and rotate them after demos.

## Assumptions

- The assignment targets Binance USDT-M Futures Testnet.
- Symbols are expected to end with `USDT`.
- LIMIT and STOP-LIMIT orders use `GTC` by default.
- STOP-LIMIT is implemented as Binance Futures `STOP` with `price`, `stopPrice`, and `timeInForce`.

## Troubleshooting

- `Missing Binance credentials`: create `.env` from `.env.example`.
- `Authentication failed`: regenerate testnet API keys and check for whitespace.
- `Network failure`: verify internet access and the testnet URL.
- `Price required`: pass `--price` for LIMIT and STOP_LIMIT orders.
- `Stop price required`: pass `--stop-price` for STOP_LIMIT orders.
- Docker cannot find `.env`: create `.env`, or run the default dry-run command directly with `docker build` and `docker run`.

## Future Improvements

- Exchange metadata validation for tick size and step size.
- Position and balance commands.
- Cancel order and open orders commands.
- Structured JSON logs for centralized observability.
- CI workflow for linting, tests, and Docker build checks.
- Optional strategy engine while keeping manual CLI order placement.

## GitHub Repository Polish

Repository description:

> Production-style Python CLI trading bot for Binance USDT-M Futures Testnet with Typer, Rich, validation, rotating logs, Docker, and pytest.

Recommended topics:

```text
python, binance, futures, trading-bot, testnet, typer, rich, docker, pytest, mlops, fintech
```

Meaningful commit message suggestions:

```text
feat: scaffold Binance Futures Testnet trading bot
feat: add order validation and payload service
feat: implement Rich Typer CLI with dry-run and health checks
test: add validator and order service unit tests
docs: add recruiter-ready README and Docker usage
```

## Submission Checklist

- [x] MARKET order support
- [x] LIMIT order support
- [x] BUY and SELL support
- [x] STOP-LIMIT bonus support
- [x] CLI input validation
- [x] Rich order summary and response display
- [x] Rotating file logs
- [x] Exception handling for validation, config, API, auth, network, and timeout failures
- [x] `.env.example` and no hardcoded secrets
- [x] Dockerfile and docker-compose.yml
- [x] Unit tests
- [x] Sample logs
- [x] Professional README
- [x] GitHub repo description, topics, commit suggestions, screenshot descriptions
