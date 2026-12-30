# Campari Duty Free Index

Campari prices at airports are strangely hard to compare. This project started as a joke when Denis was bored at an airport after a conference and wondered whether duty-free prices were really bargains or just inflated.

Denis began collecting the price of the most common duty-free item he could think of: Campari. He started with the airports on his own trips, then friends began sending prices through Instagram stories. The project is now open source, so anyone can add a price from a new airport.

The map shows the latest bottle price recorded for each airport, and the table ranks all recorded prices in EUR. Non-EUR prices use the exchange rate saved when they are added.

## Add a price

Contributions are welcome. Please edit `prices.json` and use a valid IATA airport code, for example `FCO` for Rome Fiumicino.

1. Fork this repository and create a branch.
2. Add one entry to `prices.json` with the airport code, price, currency, bottle size, observation date, and contributor name. For example:

   ```json
   {
     "airport": "FCO",
     "price": 15.99,
     "currency": "EUR",
     "size_ml": 1000,
     "date": "2026-12-26",
     "contributor": "your_name (optional)"
   }
   ```

   Add `"condition"` or `"promotion"` when relevant.
3. Push the branch and open a pull request. No need to run or update `update.py` or `index.html`.

## Proof of price

Please add a clear picture of the Campari shelf label or bottle price to the pull request as proof. Attach the image to the PR description and mention the airport code and date shown in the picture.

Please do not travel just to save on Campari based on this index. It is community-collected, many parts were vibecoded, and a shelf price may change after a report.

## Telegram price updater

`campari_updater.py` provides handlers for an existing bot built with
`python-telegram-bot` 20.x through 22.x. Keep the existing bot's `Application`
and polling loop. Add this import to the bot's entry-point module:

```python
from campari_updater import register_handlers
```

Register the handlers on the existing `Application` before its existing
`run_polling()` call, using the variable name your bot uses for that
application:

```python
register_handlers(application)
```

This adds photo, correction/cancel command, and confirmation-button handlers;
it does not create another bot or polling loop. The updater registers in
handler group 1 by default. If that group already has handlers that process
these same updates, choose an unused group, for example
`register_handlers(application, group=2)`.

If the bot and this project are in different folders, make the directory
containing `campari_updater.py` importable by the bot process using
`PYTHONPATH`. For example, replace the placeholder paths below with the actual
directories. Keep the existing bot's working directory unchanged if it uses
relative paths for credentials, logs, or other files:

```sh
cd /path/to/your-existing-bot
PYTHONPATH=/path/to/campari-dutyfree-index python main.py
```

Install the Campari project's requirements into the same virtual environment
used to run the bot (activate it first, or use that environment's Python):

```sh
python -m pip install -r /path/to/campari-dutyfree-index/requirements.txt
```

For a service manager such as systemd, set `PYTHONPATH` to the Campari project
directory in the existing bot service's environment, and retain its existing
working directory. Set these variables in the same environment:

- `TELEGRAM_UPDATER_ALLOWED_USER_IDS`: comma-separated Telegram user IDs allowed to add prices.
- `OPENROUTER_API_KEY`: OpenRouter API key.
- `OPENROUTER_MODEL`: the vision-capable OpenRouter model ID to use (choose/configure this separately).
- Optional: `OPENROUTER_SITE_URL` and `OPENROUTER_APP_NAME` for OpenRouter request metadata.

You can provide these values through the bot's environment or with a `.env`
file in the same directory as `campari_updater.py`. To use a file, copy
`.env.example` to `.env` in the Campari project directory and replace the
example Telegram user ID and OpenRouter API key. The updater loads this
project-local file when imported, regardless of the bot's working directory;
variables already set in the process environment take precedence. The real
`.env` file is Git-ignored. Keep it private and do not commit it.

The existing bot keeps using its own Telegram token; do not create a second
bot token or poller. The updater allowlist requires numeric Telegram **user
IDs** (the people allowed to submit and confirm entries), not chat or group
IDs.

The bot previews extracted values and writes nothing until an allowed user
confirms. It uses the Telegram message date (UTC) as the entry date. If an
extracted field needs correction, use `/price_correct` with a JSON object, for
example `/price_correct {"airport":"GYD","price":19.5,"currency":"AZN"}`.
Use `/price_cancel` to discard a pending entry. Photos are sent to OpenRouter
for analysis; pending entries are held in memory until confirmed or the bot
restarts. If the existing application has persistence enabled, follow its
configured `user_data` persistence behavior.
