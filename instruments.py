import json, os, random
from faker import Faker
from datetime import datetime

fake = Faker()
random.seed(42)

os.makedirs("data", exist_ok=True)

INSTRUMENT_SCHEMA = {
    "Mutual Fund": [
        ("Equities (common & preferred shares)", 0.08),
        ("Bonds (corporate, municipal, government)", 0.035),
        ("Money market instruments (T-bills, etc.)", 0.02),
        ("Hybrid securities (convertible bonds, etc.)", 0.055),
        ("Mutual fund units (fund-of-funds)", 0.065),
    ],
    "Exchange-Traded Fund": [
        ("Equities (S&P 500, MSCI)", 0.08),
        ("Bonds (government, corporate)", 0.03),
        ("Commodities (gold, oil futures)", 0.05),
        ("Derivatives (options, futures)", (-0.20, 0.20)),  # range
    ],
    "Pension Fund": [
        ("Equities (domestic & international)", 0.07),
        ("Bonds (government, corporate)", 0.03),
        ("Real estate (REITs, direct property)", 0.065),
        ("Private equity (PE funds)", 0.16),
        ("Infrastructure debt/equity", 0.16),
        ("Alternative assets (hedge funds, commodities)", 0.075),
    ],
    "Private Equity Fund": [
        ("Equity stakes in private companies", 0.20),
        ("Mezzanine financing", 0.16),
        ("Convertible preferred stock", 0.16),
        ("Leveraged buyout debt", 0.185),
        ("Distressed debt", 0.16),
    ],
    "Hedge Fund": [
        ("Equities (long/short)", 0.10),
        ("Bonds (high-yield, distressed)", 0.08),
        ("Derivatives (options, futures)", (-0.15, 0.15)),
        ("Commodities (spot or derivatives)", 0.025),
        ("Structured products (CDOs, CLOs)", 0.085),
    ],
    "Sovereign Wealth Fund": [
        ("Global equities (public companies)", 0.07),
        ("Fixed income (sovereign & corporate bonds)", 0.03),
        ("Private equity (direct or via PE funds)", 0.16),
        ("Real estate (commercial, residential)", 0.065),
        ("Infrastructure projects", 0.08),
        ("Alternative assets (hedge funds, commodities)", 0.075),
    ],
    "Money Market Fund": [
        ("Treasury bills", 0.015),
        ("Commercial paper", 0.02),
        ("Certificates of deposit (CDs)", 0.02),
        ("Repurchase agreements (repos)", 0.015),
        ("Short-term municipal notes", 0.02),
        ("Bankers' acceptances", 0.02),
    ],
    "REIT": [
        ("Direct property holdings", 0.065),
        ("Mortgage-backed securities (MBS)", 0.05),
        ("Property development loans", 0.08),
    ],
    "Infrastructure Fund": [
        ("Equity stakes in infrastructure assets", 0.08),
        ("Project finance debt", 0.065),
        ("Infrastructure bonds", 0.065),
        ("Public-private partnership (PPP) investments", 0.08),
    ],
    "Multi-Asset Fund": [
        ("Equities (domestic & global)", 0.08),
        ("Bonds (government, corporate)", 0.035),
        ("Real estate (REITs or direct)", 0.065),
        ("Commodities (futures, ETFs)", 0.05),
    ],
}

CURRENCIES = ["USD", "EUR", "GBP"]

def generate_instruments():
    instruments = []
    instrument_counter = 5000

    for fund_type, instr_list in INSTRUMENT_SCHEMA.items():
        for name, growth in instr_list:
            instrument_counter += 1
            if isinstance(growth, tuple):
                # pick random value in range
                growth_rate = round(random.uniform(growth[0], growth[1]), 4)
            else:
                # add ±2% random noise for realism
                growth_rate = round(random.uniform(growth * 0.98, growth * 1.02), 4)

            instruments.append({
                "instrument_id": f"instr_{instrument_counter}",
                "fund_type": fund_type,
                "instrument_name": name,
                "growth_rate": growth_rate,
                "risk_rating": random.choice(["Low", "Medium", "High"]),
                "currency": random.choice(CURRENCIES),
                "last_price": round(random.uniform(10, 500), 2),
                "created_at": fake.date_time_this_year().isoformat() + "Z"
            })

    return instruments

if __name__ == "__main__":
    data = generate_instruments()
    with open("data/instruments.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"✅ Generated {len(data)} instruments and saved to data/instruments.json")
