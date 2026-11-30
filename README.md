# C++ Electronic Exchange Matching Engine  

## Simulates how a stock exchange processes orders  

## Design  

### Include  

* Order.h: properties of an order  
    * id, side (buy/sell), price, quantity, timestamp  
* Trade.h: properties of a completed trade    
    * buy order id, sell order id, price, quantity
* OrderBook.h: properties of the order book  
    * Add order, cancel order, get best bid, get best ask  


Order:
    Represents a limit order.

Trade:
    Represents an execution.

OrderBook:
    Maintains active buy and sell orders.

MatchingEngine:
    Applies matching rules and generates trades.

## Desktop interface

Run `make gui` from the project directory. This builds the C++ order session and
opens the desktop window. You need Make, a C++17 compiler, and Python 3 with Tkinter
(`python3 -m tkinter` checks that Tk is available). To use another Python
installation, run `make gui PYTHON=/path/to/python3`.

- Choose **Buy / Bid** or **Sell / Ask**, enter a positive limit price with up to
  two decimal places and a positive whole-unit quantity, then select **Submit order**.
- Orders execute against eligible resting orders. The book shows any open
  remainder in price-time order, and **Recent trades** shows each execution.
- Select an open order and choose **Cancel selected order** to remove it.

The book starts empty and lives in memory for the lifetime of the window.
Run `make test` for the C++ order-book tests or `make benchmark` for the simulator.

If the macOS linker reports an unknown architecture in the selected SDK, build
with the Command Line Tools SDK symlink instead. This worked on the development Mac.

```sh
SDKROOT="$(xcode-select -p)/SDKs/MacOSX.sdk" make gui
```
