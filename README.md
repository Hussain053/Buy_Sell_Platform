# Delta BTC Options Terminal

Real Delta Exchange India market data dashboard and staged backend foundation for BTC option straddle workflows. The workspace was empty when implementation began, so this repository now provides a new React/Vite frontend and FastAPI backend.

## Current implementation

- Live public BTC ticker, BTC options tickers, product metadata and historical candles from Delta's India production API.
- Delta public WebSocket connection for ticker, BTC index spot and 1-minute candles, with reconnect and a visible connection state.
- Same-strike, same-expiry call/put candidate matching using current bid/ask quotes, spread and maximum combined quoted premium.
- Optional private account reads for wallet balances, BTC positions and open option orders. API keys stay in backend environment variables.
- SQLite persistence for strategy settings and trade records.
- React dashboard with persistent light and dark themes, live market charts, connection health, option chain, and candidate straddle panel.

## Real order controls and wallet funds

The dashboard now supports manually confirmed BTC long-straddle BUY orders and reduce-only SELL-to-close orders. The order budget is capped at **$3 total premium for both legs**, with integer contract quantity calculated from each live product's contract value, current ask, product fee rates, and an 18% India fee tax estimate. It checks the Delta USD available balance before submission. Actual fill prices and commissions are stored for realised P&L after a confirmed close.

The app uses money already available in the Delta USD wallet. Deposits and withdrawals are not initiated by this app; fund the exchange wallet through Delta's account interface.

Real orders remain locked until both conditions are met: `LIVE_TRADING_ENABLED=true` in `backend/.env`, and the dashboard's **Enable live trading** action is confirmed. Each buy and close also requires a separate browser confirmation. The default is `false`; backend restart disarms live trading. The two legs are IOC limit orders and are not atomic. If fills differ, the backend submits reduce-only recovery for the excess; if that recovery cannot be confirmed, it raises an urgent recovery state. Do not arm trading until credentials and wallet funds are verified.

This is manually triggered execution; the configured strategy does not run an unattended signal loop. Private WebSocket account updates, automated exit targets/stops, full exchange-fill reconciliation, and automatic position monitoring remain future work. The USD cost preview uses live contract values and product fee fields, but Delta remains authoritative for final fees and fills.

## Requirements

- Python 3.10+
- Node.js 20+
- No paid data/API subscription. Exchange fees still apply to trades.

## Run locally

In PowerShell, from this project root:

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL, normally `http://localhost:5173`. The backend is at `http://localhost:8000`; `/docs` exposes the local API schema.

## Credentials

For public market data, no credentials are needed. Configure `DELTA_API_KEY` and `DELTA_API_SECRET` in `backend/.env` for private wallet, order, and position endpoints. Delta's current docs indicate that wallet/order/position access requires a Trading-permission API key. Do not put credentials in frontend files or commit `.env`. Keep `LIVE_TRADING_ENABLED=false` until you intend to unlock real order controls.

## Verify real data

- Backend health: `http://localhost:8000/api/health`
- BTC ticker: `http://localhost:8000/api/market/btc`
- Options: `http://localhost:8000/api/market/options`
- BTC candles: `http://localhost:8000/api/market/candles?symbol=BTCUSD&resolution=1m`
- Browser WebSocket: `ws://localhost:8000/api/stream`

These routes proxy Delta's production responses. If Delta is unreachable or returns an error, the dashboard shows an error; it does not generate replacement prices or fills.

## API references checked

Implementation references the official [Delta Exchange API documentation](https://docs.delta.exchange/): India production REST `https://api.india.delta.exchange`, filtered `/v2/tickers` for options, `/v2/history/candles`, `/v2/l2orderbook/{symbol}`, HMAC-SHA256 private request signing, and public socket `wss://public-socket.india.delta.exchange`. Delta documents option symbol form `C-BTC-{strike}-{ddmmyy}` / `P-BTC-{strike}-{ddmmyy}` and compact WebSocket ticker/candle messages.
