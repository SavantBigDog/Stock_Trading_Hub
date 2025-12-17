# Curated lists of top liquid stocks by sector for the screener

SECTOR_LISTS = {
    "Technology": [
        "AAPL", "MSFT", "NVDA", "AMD", "AVGO", "CRM", "ADBE",
        "INTC", "CSCO", "ORCL", "QCOM", "TXN", "IBM", "AMAT", "MU", "NOW", "LRCX"
    ],
    "Finance": [
        "JPM", "BAC", "WFC", "C", "GS", "MS", "BLK", "AXP", "V", "MA",
        "SCHW", "USB", "PNC", "TFC", "COF", "BK", "STT", "AIG", "MET", "PRU"
    ],
    "Healthcare": [
        "LLY", "UNH", "JNJ", "MRK", "ABBV", "TMO", "PFE", "ABT", "DHR", "BMY",
        "AMGN", "ISRG", "ELV", "GILD", "SYK", "REGN", "VRTX", "CVS", "CI", "MCK"
    ],
    "Consumer Discretionary": [
        "AMZN", "TSLA", "HD", "MCD", "NKE", "SBUX", "LOW", "TJX", "BKNG", "TGT",
        "F", "GM", "MAR", "HLT", "LVS", "YUM", "CMG", "ROST", "ORLY", "AZO"
    ],
    "Consumer Staples": [
        "PG", "COST", "WMT", "KO", "PEP", "PM", "MO", "EL", "CL", "KMB",
        "GIS", "SYY", "STZ", "ADM", "K", "HSY", "TSN", "CAG", "MKC", "CHD"
    ],
    "Energy": [
        "XOM", "CVX", "COP", "SLB", "EOG", "MPC", "PSX", "VLO", "OXY", "HES",
        "KMI", "WMB", "BKR", "HAL", "DVN", "FANG", "TRGP", "CTRA", "MRO", "APA"
    ],
    "Industrials": [
        "GE", "CAT", "UNP", "HON", "UPS", "BA", "LMT", "ADP", "DE", "RTX",
        "MMM", "CSX", "NSC", "ITW", "ETN", "EMR", "GD", "NOC", "FDX", "WM"
    ],
    "Utilities": [
        "NEE", "DUK", "SO", "SRE", "AEP", "D", "PEG", "EXC", "XEL", "ED",
        "EIX", "WEC", "DTE", "ETR", "PPL", "AEE", "CMS", "CNP", "FE", "ATO"
    ],
    "Materials": [
        "LIN", "SHW", "FCX", "APD", "ECL", "NEM", "DOW", "CTVA", "DD", "PPG",
        "VMC", "MLM", "ALB", "LYB", "CF", "MOS", "FMC", "EMN", "CE", "AVY"
    ],
    "Real Estate": [
        "PLD", "AMT", "EQIX", "CCI", "PSA", "O", "SPG", "VICI", "DLR", "WELL",
        "AVB", "EQR", "CBRE", "CSGP", "WY", "INVH", "ARE", "VTR", "ESS", "MAA"
    ],
    "Communication Services": [
        "GOOGL", "META", "NFLX", "DIS", "CMCSA", "TMUS", "VZ", "T", "CHTR", "WBD",
        "PARA", "FOXA", "OMC", "IPG", "LYV", "SIRI", "NWSA", "TTWO", "EA", "MTCH"
    ]
}

# Helper to get all tickers
def get_all_tickers():
    all_tickers = set()
    for tickers in SECTOR_LISTS.values():
        all_tickers.update(tickers)
    return list(all_tickers)
