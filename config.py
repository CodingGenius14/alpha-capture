BENCHMARK = "SPY"

UNIVERSE = [
    # Benchmark
    "SPY",
    # Information Technology
    "AAPL", "MSFT", "NVDA", "AVGO", "ORCL",
    # Financials
    "JPM", "BAC", "WFC", "GS", "MS",
    # Health Care
    "UNH", "JNJ", "LLY", "MRK", "PFE",
    # Energy
    "XOM", "CVX", "COP", "EOG", "SLB",
    # Consumer Staples
    "PG", "KO", "PEP", "WMT", "COST",
    # Consumer Discretionary
    "AMZN", "TSLA", "HD", "MCD", "NKE",
    # Industrials
    "CAT", "HON", "UNP", "LMT", "DE",
    # Utilities
    "NEE", "DUK", "SO", "D", "AEP",
    # Communication Services
    "GOOGL", "META", "NFLX", "DIS", "VZ",
    # Materials
    "APD", "SHW", "NEM",
    # Real Estate
    "PLD", "AMT",
]

TICKERS = [BENCHMARK] + UNIVERSE

START_DATE = "2014-01-01"
