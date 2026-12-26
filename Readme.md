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