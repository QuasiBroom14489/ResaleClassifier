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


# percentile calculation we want to calculate p percentile of list of prices. Result = Lower + weight(Upper-Lower)
def percentile(prices, p):
    if not 0 <= p <= 1:
        raise ValueError("P must be between 0 and 1")

    if not prices:
        return None

    prices = sorted(prices)
    n = len(prices)
    position = p * (n - 1)

    lower = int(position)
    # if lower != n-1:
    #     upper = lower + 1
    upper = min(lower + 1, n - 1)

    weight = position - lower

    return prices[lower] + weight * (prices[upper] - prices[lower])
