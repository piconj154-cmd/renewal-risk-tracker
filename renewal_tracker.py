import csv, argparse, os
from datetime import datetime, date

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

WEIGHTS = {
        "renewal_window":25,
        "headcount_change":20,
        "exec_sponsor":15,
        "support_sentiment":15,
        "auto_renewal":10,
        "overdue_invoices":10,
        "qbr_recency":5
}

RISK_LABELS = {
        "low":(67,100),
        "medium":(34,66),
        "high":(0,33)
}
ACTIONS = {
    "high":["Schedule executive business review within 2 weeks","Loop in your manager before next client touchpoint","Prepare a value realization deck showing ROI","Identify internal champion — do not rely on single contact"],
    "medium":["Schedule check-in call within 30 days","Send a mid-year usage and outcomes summary","Confirm renewal intent at next touchpoint"],
    "low":["Maintain regular cadence","Identify upsell or expansion opportunity"],
}

def score_renewal_window(contract_end, today):
    d = (datetime.strptime(contract_end, "%Y-%m-%d").date() - today).days
    if d < 0: return 0
    elif d <= 30: return 10
    elif d <= 60: return 25
    elif d <= 90: return 45
    elif d <= 180: return 70
    else: return 100

def score_headcount_change(p):
    p = float(p)
    if p >= 10: return 100
    elif p >= 0: return 75
    elif p >= -10: return 50
    elif p >= -20: return 25
    else: return 0

def score_exec_sponsor(v): return 100 if v.strip().lower()=="yes" else 0
def score_support_sentiment(v): return {"positive":100,"neutral":50,"negative":0}.get(v.strip().lower(),50)
def score_auto_renewal(v): return 100 if v.strip().lower()=="yes" else 30
def score_overdue_invoices(n):
    n=int(n)
    if n==0: return 100
    elif n==1: return 60
    elif n==2: return 30
    else: return 0

def score_qbr_recency(last_qbr, today):
    d = (today - datetime.strptime(last_qbr, "%Y-%m-%d").date()).days
    if d<=45: return 100
    elif d<=90: return 75
    elif d<=180: return 40
    else: return 0

def get_risk_label(score):
    for label,(lo,hi) in RISK_LABELS.items():
        if lo<=score<=hi: return label
    return "medium"

def days_until_renewal(contract_end, today):
    return (datetime.strptime(contract_end, "%Y-%m-%d").date() - today).days

def calculate_risk(account, today):
    breakdown = {
        "renewal_window":    score_renewal_window(account["contract_end"], today),
        "headcount_change":  score_headcount_change(account["headcount_change_pct"]),
        "exec_sponsor":      score_exec_sponsor(account["exec_sponsor_engaged"]),
        "support_sentiment": score_support_sentiment(account["support_sentiment"]),
        "auto_renewal":      score_auto_renewal(account["auto_renewal"]),
        "overdue_invoices":  score_overdue_invoices(account["invoices_overdue"]),
        "qbr_recency":       score_qbr_recency(account["last_qbr_date"], today),
    }
    composite = round(sum(breakdown[k]*(WEIGHTS[k]/100) for k in breakdown), 1)
    label = get_risk_label(composite)
    return composite, label, breakdown, ACTIONS[label]

def filter_accounts(accounts, days_window, csm_filter, today):
    result = []
    for a in accounts:
        if csm_filter and a["csm_owner"].strip().lower() != csm_filter.strip().lower():
            continue
        if days_window and days_until_renewal(a["contract_end"], today) > days_window:
            continue
        result.append(a)
    return result

def print_report(accounts, days_window, csm_filter, today):
    high   = [a for a in accounts if a["risk_label"]=="high"]
    medium = [a for a in accounts if a["risk_label"]=="medium"]
    low    = [a for a in accounts if a["risk_label"]=="low"]
    total_arr   = sum(int(a["contract_value"]) for a in accounts)
    at_risk_arr = sum(int(a["contract_value"]) for a in high)

    print("\n" + "="*62)
    print("  RENEWAL RISK TRACKER")
    print(f"  Generated : {today}")
    if csm_filter: print(f"  CSM filter: {csm_filter}")
    if days_window: print(f"  Window    : next {days_window} days")
    print("="*62)
    print(f"  Accounts in scope : {len(accounts)}")
    print(f"  Total ARR in scope: ${total_arr:,.0f}")
    print(f"  High risk ARR     : ${at_risk_arr:,.0f}  ({len(high)} accounts)")
    print(f"  Medium risk       : {len(medium)} accounts")
    print(f"  Low risk          : {len(low)} accounts")
    print("="*62)

    for title, group, marker in [
        ("HIGH RISK — act now",   high,   "!!"),
        ("MEDIUM RISK — monitor", medium, " ~"),
        ("LOW RISK — maintain",   low,    "  "),
    ]:
        if not group: continue
        print(f"\n  {title}\n")
        for a in group:
            print(f"  {marker} {a['account_name']:<26}  Score: {a['risk_score']:5.1f}  Renewal: {a['renewal_in_days']:>4}d  ARR: ${int(a['contract_value']):>7,.0f}  CSM: {a['csm_owner']}")
            print(f"       Next action: {a['top_actions'].split(' | ')[0]}")
    print()

def save_csv(accounts, output_path):
    if not accounts: return
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=accounts[0].keys())
        writer.writeheader()
        writer.writerows(accounts)

def generate_report(input_path, output_path, days_window, csm_filter, today):
    with open(input_path, newline="", encoding="utf-8") as f:
        raw = list(csv.DictReader(f))
    accounts = filter_accounts(raw, days_window, csm_filter, today)
    if not accounts:
        print("\nNo accounts matched your filters.")
        return
    scored = []
    for a in accounts:
        score, label, breakdown, actions = calculate_risk(a, today)
        scored.append({
            "account_id": a["account_id"], "account_name": a["account_name"],
            "csm_owner": a["csm_owner"], "contract_value": a["contract_value"],
            "contract_end": a["contract_end"],
            "renewal_in_days": days_until_renewal(a["contract_end"], today),
            "auto_renewal": a["auto_renewal"], "risk_score": score, "risk_label": label,
            "signal_renewal": breakdown["renewal_window"],
            "signal_headcount": breakdown["headcount_change"],
            "signal_exec": breakdown["exec_sponsor"],
            "signal_sentiment": breakdown["support_sentiment"],
            "signal_auto_renewal": breakdown["auto_renewal"],
            "signal_invoices": breakdown["overdue_invoices"],
            "signal_qbr": breakdown["qbr_recency"],
            "top_actions": " | ".join(actions),
        })
    priority = {"high":0,"medium":1,"low":2}
    scored.sort(key=lambda x: (priority[x["risk_label"]], x["renewal_in_days"]))
    print_report(scored, days_window, csm_filter, today)
    save_csv(scored, output_path)
    print(f"Report saved to: {output_path}\n")

def main():
    parser = argparse.ArgumentParser(description="Renewal risk tracker for BPO CS teams.")
    parser.add_argument("--input",  default=os.path.join(BASE_DIR,"data","accounts.csv"))
    parser.add_argument("--output", default=os.path.join(BASE_DIR,"outputs","renewal_report.csv"))
    parser.add_argument("--days",   type=int, default=0, help="Only show accounts renewing within N days")
    parser.add_argument("--csm",    type=str, default="", help='Filter by CSM name')
    args = parser.parse_args()
    generate_report(args.input, args.output, args.days, args.csm, date.today())

if __name__ == "__main__":
    main()
