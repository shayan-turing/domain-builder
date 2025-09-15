import json
import random
import re
from faker import Faker
from datetime import datetime, timedelta

fake = Faker('en_US')

def users_data():
    user_data = []
    roles = [
        {"role_id": "role_sysadmin", "name": "System Administrator"},
        {"role_id": "role_fundmgr", "name": "Fund Manager"},
        {"role_id": "role_compliance", "name": "Compliance Officer"},
        {"role_id": "role_finance", "name": "Finance Officer"},
        {"role_id": "role_trader", "name": "Trader"}
    ]

    NUM_USERS = 500
    used_emails = set()

    for i in range(1, NUM_USERS + 1):
        chosen_role = random.choice(roles)
        full_name = fake.name()
        first_name = full_name.split()[0].lower()
        last_name = full_name.split()[-1].lower()

        username = f"{first_name}.{last_name}{random.randint(1, 99)}"
        user_id = f"user_{i:04d}"

        company_domain = re.sub(r'[^a-zA-Z0-9]', '', "example").lower() + ".com"

        base_email = f"{first_name}.{last_name}@{company_domain}"
        email = base_email
        counter = 1
        while email in used_emails:
            email = f"{first_name}.{last_name}{counter}@{company_domain}"
            counter += 1
        used_emails.add(email)

        user = {
            "user_id": user_id,
            "first_name": first_name,
            "last_name": last_name,
            "username": username,
            "role_id": chosen_role["role_id"],
            "email": email,
            "active": fake.boolean(chance_of_getting_true=70),
            "created_at": fake.date_time_between(start_date='-6m', end_date='now').isoformat() + 'Z'
        }
        user_data.append(user)
    output_filename = "data/users.json"
    with open(output_filename, "w", encoding="utf-8") as json_file:
        json.dump(user_data, json_file, indent=4)




def generate_investor(i: int, complaince_officers_list):
    INVESTOR_TYPES = [
    "retail_individual", "hnwi", "family_office", "pension_fund",
    "insurance_company", "bank_trust", "corporate_treasury", "private_equity",
    "venture_capital", "hedge_fund", "mutual_fund", "sovereign_wealth_fund",
    "endowment", "anchor_investor", "strategic_partner"
    ]

    SOURCE_OF_FUNDS = ["salary", "institutional", "business_profits", "inheritance", "government_allocation"]
    COUNTRIES = ["US", "GB", "AE", "SG", "IN", "DE", "FR", "JP", "CN", "ZA"]
    investor_type = random.choice(INVESTOR_TYPES)
    kyc_status = random.choice(["approved", "pending", "rejected"])
    compliance_approved = kyc_status == "approved" and random.choice([True, True, False])

    include_tax_id = random.random() > 0.1 
    approved_by = random.choice(complaince_officers_list)

    return {
        "investor_id": f"inv_{1001+i}",
        "type": investor_type,
        "legal_name": fake.company() if "individual" not in investor_type else fake.name(),
        "registration_number": f"REG-{random.choice(COUNTRIES)}-{fake.random_int(10000, 99999)}",
        "incorporation_date": str(fake.date_between(start_date="-10y", end_date="today")),
        "country": random.choice(COUNTRIES),
        "registered_address": fake.address().replace("\n", ", "),
        "tax_id": fake.ssn() if include_tax_id else None,
        "source_of_funds": random.choice(SOURCE_OF_FUNDS),
        "kyc_status": kyc_status,
        "kyc_fields_validated": kyc_status != "rejected",
        "compliance_approval_flag": {
            "approved": compliance_approved,
            "approved_by": approved_by if compliance_approved else None,
            "approved_at": str(fake.date_time_this_year()) if compliance_approved else None
        },
        "portfolio_id": f"port_{2000+i}",
        "active": kyc_status == "approved"
    }

def generate_portfolio(investor_id: str, portfolio_id: str):
    CURRENCIES = ["USD", "EUR", "AED", "INR", "SGD", "JPY", "GBP", "ZAR"]
    return {
        "portfolio_id": portfolio_id,
        "investor_id": investor_id,
        "currency": random.choice(CURRENCIES),
        "created_at": str(fake.date_between(start_date="-6m", end_date="today")),
        "status": random.choice(["active", "inactive", "suspended"]),
        "total_value": round(random.uniform(10000, 5000000), 2)
    }

def generate_holdings(portfolio_id: str, count: int = 3):
    holdings = []
    ASSET_CLASSES = ["Mutual Funds",
            "Exchange-Traded Funds",
            "Pension Funds",
            "Private Equity Funds",
            "Hedge Funds",
            "Sovereign Wealth Funds",
            "Money Market Funds" ,
            "REITs" ,
            "Infrastructure Funds" ,
            "Multi-Asset Funds"]
    for j in range(count):
        asset_class = random.choice(ASSET_CLASSES)
        holdings.append({
            "holding_id": f"hold_{portfolio_id.split('_')[1]}_{j+1}",
            "portfolio_id": portfolio_id,
            "asset_name": fake.company(),
            "asset_class": asset_class,
            "units": random.randint(10, 5000),
            "price_per_unit": round(random.uniform(10, 500), 2),
            "last_valuation_date": str(fake.date_between(start_date="-1y", end_date="today"))
        })
    return holdings

fund_counter = 0  
def generate_fund_data(user_data, count, num_funds=5):
    manager_details_var = [u for u in user_data if u["role_id"] == "role_fundmgr"]
    compliance_officers_var = [u for u in user_data if u["role_id"] == "role_compliance"]

    manager = random.choice(manager_details_var) if manager_details_var else None
    compliance_approver = random.choice(compliance_officers_var) if compliance_officers_var else None

    def _generate_fund_name():
        prefixes = [fake.last_name(), fake.city().split()[0], fake.company().split()[0],
                    fake.word().title(), fake.color_name().title()]
        middle_terms = ["Capital", "Asset", "Investment", "Growth", "Strategic", 
                        "Global", "Prime", "Elite", "Alpha", "Beta", "Sigma",
                        "Venture", "Equity", "Holdings", "Partners", "Value"]
        suffixes = ["Fund", "Partners", "Capital", "Management", "Group",
                    "Holdings", "Investments", "Ventures", "Trust"]
        patterns = [
            lambda: f"{random.choice(prefixes)} {random.choice(middle_terms)} {random.choice(suffixes)}",
            lambda: f"{random.choice(prefixes)} {random.choice(suffixes)}",
            lambda: f"{random.choice(middle_terms)} {random.choice(suffixes)}"
        ]
        return random.choice(patterns)()

    def _generate_single_fund(fund_idx):
        fund_types = {
            "Mutual Funds": ["USD", "EUR", "GBP", "JPY"],
            "Exchange-Traded Funds": ["USD", "EUR", "GBP"],
            "Pension Funds": ["USD", "EUR", "GBP"],
            "Private Equity Funds": ["USD", "EUR", "GBP"],
            "Hedge Funds": ["USD", "EUR", "GBP"],
            "Sovereign Wealth Funds": ["USD", "EUR", "GBP"],
            "Money Market Funds" : ["USD", "EUR", "GBP"],
            "REITs" : ["USD", "EUR", "GBP"],
            "Infrastructure Funds" : ["USD", "EUR", "GBP"],
            "Multi-Asset Funds": ["USD", "EUR", "GBP"]
        }

        fund_type = random.choice(list(fund_types.keys()))
        base_currency = random.choice(fund_types[fund_type])

        size_ranges = {
            "Mutual Funds": (10_000_000, 5_000_000_000),
            "Exchange-Traded Funds": (50_000_000, 2_000_000_000),
            "Pension Funds": (200_000_000, 5_000_000_000),
            "Private Equity Funds": (50_000_000, 1_000_000_000),
            "Hedge Funds": (100_000_000, 5_000_000_000),
            "Sovereign Wealth Funds": (50_000_000, 1_000_000_000),
            "Money Market Funds" : (200_000_000, 5_000_000_000),
            "REITs" : (50_000_000, 1_000_000_000),
            "Infrastructure Funds" : (10_000_000, 5_000_000_000),
            "Multi-Asset Funds" : (10_000_000, 5_000_000_000)
        
        }

        min_size, max_size = size_ranges[fund_type]
        initial_size = random.randint(min_size // 1_000_000, max_size // 1_000_000) * 1_000_000

        approved_choices = fake.boolean(chance_of_getting_true=80)

        return {
            "fund_id": f"fund_{fund_idx:04d}",
            "name": _generate_fund_name(),
            "type": fund_type,
            "base_currency": base_currency,
            "initial_size": initial_size,
            "manager_id": manager["user_id"] if manager else None,
            "status": random.choices(["active", "inactive", "pending", "closed"], weights=[70, 15, 10, 5])[0],
            "compliance_approval": {
                "approved": approved_choices,
                "by": compliance_approver["user_id"] if approved_choices else None,
                "at": fake.date_time_this_year().isoformat() + "Z" if approved_choices else None
            },
            "created_at": fake.date_time_between(start_date='-6m', end_date='now').isoformat() + "Z"
        }

    return [_generate_single_fund(count + i) for i in range(num_funds)]


def generate_single_fund(user_data):
    global fund_counter
    fund = generate_fund_data(user_data, fund_counter, num_funds=1)[0]
    fund_counter += 1
    return fund

def generate_subscriptions(investors, funds, compliance_users):
    status_choice = random.choices(["approved", "pending"], weights = [75,25])[0]
    fund = random.choice(funds)
    compliance_approver = random.choice(compliance_users) if compliance_users else None
    investor = random.choice(investors) if investors else None
    result = {
        "subscription_id": f"sub_{6000+i+1}",
        "investor_id": investor["investor_id"],
        "fund_id": fund["fund_id"],
        "amount": round(random.uniform(50_000, 500_000), 2),
        "payment_details": {"method": "wire", "tx_ref": f"wire-{fake.random_int(1000,9999)}"},
        "status": status_choice,
        "compliance_approval": {
            "approved": True if status_choice == "approved" else False,
            "by": compliance_approver if status_choice == "approved" else None,
            "at": fake.date_time_this_year().isoformat() + 'Z' if status_choice == "approved" else None
        },
        "created_at": fake.date_time_between(start_date='-6m', end_date='now').isoformat() + 'Z'
    }
    return result

def generate_commitments(investors, funds):
    fund = random.choice(funds)
    investor = random.choice(investors) if investors else None
    result = {
                "commitment_id": f"com_{7000+i+1}",
                "investor_id": investor["investor_id"],
                "fund_id": fund["fund_id"],
                "amount": round(random.uniform(100_000, 1_000_000), 2),
                "due_date": fake.date_between(start_date='+30d', end_date='+180d').isoformat(),
                "status": random.choice(["pending", "fulfilled", "overdue"]),
                "created_at": fake.date_time_this_year().isoformat() + 'Z'
            }
    return result

def generate_redemptions(investor,funds, finance_users):
    units = random.randint(10, 500)
    price_per_unit = round(random.uniform(10, 200), 2)
    fee_pct = 0.01
    fee_amount = round(units * price_per_unit * fee_pct, 2)
    fund = random.choice(funds)
    investor = random.choice(investors) if investors else None
    return {
        "redemption_id": f"red_{8000+i+1}",
        "investor_id": investor["investor_id"],
        "fund_id": fund["fund_id"],
        "units": units,
        "requested_at": fake.date_time_between(start_date='-3m', end_date='now').isoformat() + 'Z',
        "status": random.choice(["processed", "pending"]),
        "fees": {"redemption_fee_pct": fee_pct, "fee_amount": fee_amount},
        "processed_at": fake.date_time_this_year().isoformat() + 'Z' 
    }

def generate_trades(funds, trader_users, inst_data): 
    trader_data = [ trad["user_id"] for trad in trader_users if trad["role_id"] == "role_trader"]
    trader = random.choice(trader_data)
    fund = random.choice(funds)
    fund_type = fund["type"]
    fund_type_singular = fund_type.rstrip('s') if fund_type.endswith('s') else fund_type
    instrument_id = [in_data["instrument_id"] for in_data in inst_data 
                 if in_data["fund_type"].strip().lower() == fund_type_singular.strip().lower()]
    return {
        "trade_id": f"trade_{9000+i+1}",
        "fund_id": fund["fund_id"],
        "instrument_id": random.choice(instrument_id),
        "trader_id": trader,
        "quantity": random.randint(100, 5000),
        "price": round(random.uniform(5, 500), 2),
        "timestamp": fake.date_time_this_year().isoformat() + 'Z',
        "counterparty": fake.company(),
        "status": "executed"
    }

def generate_documents(users):
    uploader = random.choice(users)
    result ={
        "doc_id": f"doc_{10000+i+1}",
        "uploaded_by": uploader["user_id"],
        "type": random.choice(["KYC", "Contract", "AuditReport"]),
        "file_name": f"{fake.file_name(extension="")}",
        "fromat": random.choice(["PDF", "DOCX", "XLSX", "CSV"]),
        "size_bytes": fake.random_int(50_000, 2_000_000),
        "confidentiality": random.choice(["highly_confedential", "internal", "restricted", "public"]),
        "status": random.choice(["available", "archived", "deleted"]),
        "created_at": fake.date_time_this_year().isoformat() + 'Z'
    }
    return result

# def generate_approvals(investors, compliance_users):
#     approvals = []
#     for i, investor in enumerate(investors):
#         if investor["kyc_status"] == "approved" and compliance_users:
#             approver = random.choice(compliance_users)
#             approvals.append({
#                 "approval_id": f"app_{11000+i+1}",
#                 "entity_type": "investor_onboarding",
#                 "entity_id": investor["investor_id"],
#                 "approved_by": approver["user_id"],
#                 "role": "Compliance Officer",
#                 "approval_code": f"APP-COMP-{1000+i+1}",
#                 "approved_at": fake.date_time_this_year().isoformat() + 'Z'
#             })
#     return approvals

def generate_audit_trail(users, funds):
    actor = random.choice(users)
    fund = random.choice(funds)
    results =({
        "audit_id": f"audit_{12000+i+1}",
        "actor_user_id": actor["user_id"],
        "action": random.choice(["create_fund", "update_fund", "approve_subscription"]),
        "target_id": fund["fund_id"],
        "timestamp": fake.date_time_this_year().isoformat() + 'Z',
        "details": fake.sentence()
    })
    return results

    

compliance_users = "data/users.json"
with open(compliance_users, "r") as u:
    data = json.load(u)
compliance_officers = [user["user_id"] for user in data if user["role_id"] == "role_compliance"]


instruments = "data/instruments.json"
with open(instruments, "r") as u:
    ins_data = json.load(u)

investors = []
portfolios = []
holdings = []
funds = []
subscriptions = []
redemptions= []
trades = []
documents = []
audit_trails = []

for i in range(500):
    inv = generate_investor(i, compliance_officers)
    investors.append(inv)

    port = generate_portfolio(inv["investor_id"], inv["portfolio_id"])
    portfolios.append(port)

    portfolio_holdings = generate_holdings(port["portfolio_id"], random.randint(1, 3))

    for h in portfolio_holdings:
        fund = generate_single_fund(data)  
        h["fund_id"] = fund["fund_id"]
        fund["type"] = h["asset_class"]
        
        funds.append(fund)

    holdings.extend(portfolio_holdings)
    
    subscription_generate = generate_subscriptions(investors, funds, compliance_officers)
    subscriptions.append(subscription_generate)
    
    redemption_generate = generate_redemptions(investors, funds, compliance_officers)
    redemptions.append(redemption_generate)
    
    generate_traders = generate_trades(funds, data, ins_data)
    trades.append(generate_traders)
    
    generated_documents = generate_documents(data)
    documents.append(generated_documents)
    
    audited_trials = generate_audit_trail(data,funds)
    audit_trails.append(audited_trials)
    
    
with open("data/investors.json", "w") as f:
    json.dump(investors, f, indent=2)

with open("data/portfolios.json", "w") as f:
    json.dump(portfolios, f, indent=2)

with open("data/holdings.json", "w") as f:
    json.dump(holdings, f, indent=2)

with open("data/funds.json", "w") as f:
    json.dump(funds, f, indent=2)

with open("data/subscriptions.json", "w") as f:
    json.dump(subscriptions, f, indent=2)
    
with open("data/redemptions.json", "w") as f:
    json.dump(redemptions, f, indent=2)

with open("data/trades.json", "w") as f:
    json.dump(trades, f, indent=2)

with open("data/documents.json", "w") as f:
    json.dump(documents, f, indent=2)

with open("data/audit_trials.json", "w") as f:
    json.dump(audit_trails, f, indent=2)

