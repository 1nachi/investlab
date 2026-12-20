"""Single entry-point runner that executes all 10 E2E test files sequentially."""
import subprocess
import sys
from datetime import datetime
from pathlib import Path

TESTS = [
    "test_tc01_stock_details.py",
    "test_tc02_price_chart.py",
    "test_tc03_prevent_overspending.py",
    "test_tc04_buy_max_button.py",
    "test_tc05_portfolio_allocation.py",
    "test_tc06_sell_realized_pl.py",
    "test_tc07_reset_portfolio.py",
    "test_tc08_ai_coach_feedback.py",
    "test_tc09_prevent_duplicate_trade.py",
    "test_tc10_invalid_sell_preserves_state.py",
]


def main():
    base = Path(__file__).parent
    passed = 0
    failed = []

    print(f"=== InvestLab E2E Suite | {datetime.now().strftime('%d.%m.%Y %H:%M')} ===\n")
    for test_file in TESTS:
        result = subprocess.run([sys.executable, str(base / test_file)], capture_output=True, text=True)
        if result.returncode == 0:
            passed += 1
            print(result.stdout.strip())
        else:
            failed.append(test_file)
            print(f"FAIL: {test_file}")
            print(result.stderr.strip())

    print(f"\n=== Summary: {passed}/{len(TESTS)} passed ===")
    if failed:
        print("Failed tests:", ", ".join(failed))
        sys.exit(1)


if __name__ == "__main__":
    main()
