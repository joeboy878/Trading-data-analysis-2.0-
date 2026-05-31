"""
Binance Futures Trading Data Analysis
======================================
A data annotation and pattern detection pipeline for 316 Binance futures trades.
Demonstrates: data cleaning, classification, statistical aggregation, insight extraction.

Author: Joeboy Zhang (张靖宇)
"""

import csv
import glob
import os
from datetime import datetime
from collections import defaultdict


def safe_float(value):
    """Parse float safely, returning 0.0 for invalid values."""
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0


def load_trades(filepath):
    """Load and parse Binance futures CSV export."""
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f, delimiter=',')
        return list(reader)


def classify_trades(trades):
    """
    Annotate each trade with:
    - Win/Loss classification
    - Direction (Long/Short)
    - Pair-based grouping
    """
    results = []
    wins, losses = [], []
    long_pnls, short_pnls = [], []
    pair_stats = defaultdict(lambda: {'count': 0, 'pnl': 0.0, 'wins': 0})

    for trade in trades:
        pnl = safe_float(trade.get('结算盈亏', 0))
        direction = trade.get('持仓方向', '')

        if pnl == 0:
            continue

        results.append(pnl)

        if pnl > 0:
            wins.append(pnl)
        else:
            losses.append(pnl)

        if direction == 'Long':
            long_pnls.append(pnl)
        else:
            short_pnls.append(pnl)

        pair = trade.get('代币名称/币种名称/币对', 'Unknown')
        pair_stats[pair]['count'] += 1
        pair_stats[pair]['pnl'] += pnl
        if pnl > 0:
            pair_stats[pair]['wins'] += 1

    return results, wins, losses, long_pnls, short_pnls, pair_stats


def compute_monthly(trades):
    """Aggregate PnL by month from trade close timestamps."""
    monthly = defaultdict(lambda: {'pnl': 0.0, 'count': 0})
    for trade in trades:
        try:
            close_time = datetime.strptime(trade.get('已关闭', ''), '%y-%m-%d %H:%M:%S')
            pnl = safe_float(trade.get('结算盈亏', 0))
            month_key = close_time.strftime('%Y-%m')
            monthly[month_key]['pnl'] += pnl
            monthly[month_key]['count'] += 1
        except (ValueError, KeyError):
            continue
    return monthly


def print_report(trades, pnls, wins, losses, long_pnls, short_pnls, pair_stats, monthly):
    """Generate structured analysis report."""
    total_pnl = sum(pnls)
    win_rate = len(wins) / len(pnls) * 100 if pnls else 0
    avg_win = sum(wins) / len(wins) if wins else 0
    avg_loss = sum(losses) / len(losses) if losses else 0
    profit_factor = sum(wins) / abs(sum(losses)) if sum(losses) != 0 else float('inf')

    print('=' * 65)
    print('       Binance Futures Trading Analysis Report')
    print('=' * 65)
    print(f'Total Trades: {len(pnls)}  Wins: {len(wins)}  Losses: {len(losses)}  Win Rate: {win_rate:.1f}%')
    print(f'Total P&L: {total_pnl:+.2f} USDT')
    print(f'Avg Win: {avg_win:+.2f}  Avg Loss: {avg_loss:+.2f}')
    print(f'Win/Loss Ratio: {abs(avg_win / avg_loss):.2f}' if avg_loss else '')
    print(f'Profit Factor: {profit_factor:.2f}')
    print(f'Largest Win: {max(pnls):+.2f}  Largest Loss: {min(pnls):+.2f}')
    print()

    # Long vs Short
    print('-' * 65)
    print('       Long vs Short Comparison')
    print('-' * 65)
    lt, st = len(long_pnls), len(short_pnls)
    lw = sum(1 for p in long_pnls if p > 0)
    sw = sum(1 for p in short_pnls if p > 0)
    ls_total, ss_total = sum(long_pnls), sum(short_pnls)
    print(f'Long:  {lt:>4} trades  {lw/lt*100:.1f}% WR  {ls_total:>+10.2f} USDT  avg {ls_total/lt:+.2f}' if lt else '')
    print(f'Short: {st:>4} trades  {sw/st*100:.1f}% WR  {ss_total:>+10.2f} USDT  avg {ss_total/st:+.2f}' if st else '')
    print()

    # Top pairs
    print('-' * 65)
    print('       Top & Bottom Performing Pairs')
    print('-' * 65)
    sorted_pairs = sorted(pair_stats.items(), key=lambda x: x[1]['pnl'], reverse=True)
    print(f'{"Pair":<22} {"Trades":<8} {"Win Rate":<10} {"Total P&L":>10}')
    print('-' * 52)
    for pair, stats in sorted_pairs[:10]:
        wr = stats['wins'] / stats['count'] * 100
        print(f'{pair:<22} {stats["count"]:<8} {wr:>6.1f}%   {stats["pnl"]:>+10.2f}')
    print('...')
    for pair, stats in sorted_pairs[-5:]:
        wr = stats['wins'] / stats['count'] * 100
        print(f'{pair:<22} {stats["count"]:<8} {wr:>6.1f}%   {stats["pnl"]:>+10.2f}')

    # Monthly
    print()
    print('-' * 65)
    print('       Monthly P&L')
    print('-' * 65)
    for month in sorted(monthly.keys()):
        d = monthly[month]
        print(f'  {month}:  {d["count"]:>3} trades  |  {d["pnl"]:>+10.2f} USDT')

    # P&L Distribution
    print()
    print('-' * 65)
    print('       P&L Distribution')
    print('-' * 65)
    ranges = [(-300, -100), (-100, -50), (-50, -10), (-10, -1), (-1, 0),
              (0, 1), (1, 10), (10, 50), (50, 110)]
    for lo, hi in ranges:
        count = sum(1 for p in pnls if lo <= p < hi)
        bar = '#' * max(count, 1)
        print(f'  {lo:>6.0f} ~ {hi:>6.0f}: {count:>4} trades  {bar}')


def main():
    """Main entry point — find CSV, load, analyze, report."""
    desktop = os.path.expanduser(r'~\Desktop')
    csv_files = glob.glob(os.path.join(desktop, '**', '*.csv'), recursive=True)
    filepath = next((f for f in csv_files if 'binance' in f.lower() or 'Binance' in f), None)

    if not filepath:
        print('No Binance CSV found on Desktop.')
        return

    print(f'Loading: {os.path.basename(filepath)}\n')
    trades = load_trades(filepath)
    pnls, wins, losses, long_pnls, short_pnls, pair_stats = classify_trades(trades)
    monthly = compute_monthly(trades)
    print_report(trades, pnls, wins, losses, long_pnls, short_pnls, pair_stats, monthly)


if __name__ == '__main__':
    main()
