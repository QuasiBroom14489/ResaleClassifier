# Calculate median - check list not empty, create sorted copy, get len, return // 2 (integer division). Worst case nlogn because sorted function
def median(prices):
    if not prices:
        return None

    prices = sorted(prices)
    n = len(prices)
    mid = n // 2

    if n % 2 == 0:
        return (prices[mid - 1] + prices[mid]) / 2

    return prices[mid]
