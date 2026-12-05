"""Revenue per month: python3 revenue.py <sales.csv>"""
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

from prices import load_prices, price_on
from sales import load_sales


def line_total(sale, periods):
    return sale.qty * price_on(periods, sale.sku, sale.day)


def main(path):
    periods = load_prices(Path(__file__).with_name("prices.csv"))
    months = defaultdict(Decimal)
    for sale in load_sales(path):
        if price_on(periods, sale.sku, sale.day) is None:
            print(f"no price for {sale.sku} on {sale.day}, left out", file=sys.stderr)
            continue
        months[sale.day.strftime("%Y-%m")] += line_total(sale, periods)
    print(f"{'month':<8} {'revenue':>10}")
    for month, total in sorted(months.items()):
        print(f"{month:<8} {total:>10,.2f}")
    print(f"{'total':<8} {sum(months.values()):>10,.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
