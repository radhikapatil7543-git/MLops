import pandas as pd
import numpy as np

np.random.seed(42)

rows = 10000
base_price = 100

prices = base_price + np.cumsum(np.random.randn(rows))
open_price = prices + np.random.randn(rows)
high_price = open_price + abs(np.random.randn(rows))
low_price = open_price - abs(np.random.randn(rows))
close_price = prices
volume = np.random.randint(1000,10000,rows)

df = pd.DataFrame({
    "open": open_price,
    "high": high_price,
    "low": low_price,
    "close": close_price,
    "volume": volume
})

df.to_csv("data.csv", index=False)
print("data.csv generated successfully")
