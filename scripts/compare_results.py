#!/usr/bin/env python3
"""
Compare performance results across multiple servers or time periods
"""

import json
import sys
from pathlib import Path
from typing import List, Dict
from datetime import datetime


def load_results(result_files: List[str]) -> List[Dict]:
    """Load all result files"""
    results = []
    for file in result_files:
        try:
            with open(file) as f:
                results.append(json.load(f))
        except Exception as e:
            print(f"Error loading {file}: {e}", file=sys.stderr)
    return results


def print_comparison_table(results: List[Dict]):
    """Print comparison table"""
    print("\n" + "="*120)
    print("PERFORMANCE RESULTS COMPARISON")
    print("="*120)

    print(f"\n{'Server':<40} {'Date':<20} {'CPU (evt/s)':<15} {'Disk R':<12} {'Disk W':<12} "
          f"{'Score':<10} {'Improve':<10}")
    print("-" * 120)

    for r in sorted(results, key=lambda x: x.get('final_result', {}).get('score', 0), reverse=True):
        server = r.get('server', 'Unknown')[:38]
        timestamp = r.get('timestamp', '')[:19]

        final = r.get('final_result', {})
        cpu = final.get('cpu_events_per_sec', 0)
        disk_r = final.get('disk_read_mbps', 0)
        disk_w = final.get('disk_write_mbps', 0)
        score = final.get('score', 0)
        improve = r.get('improvement_percent', 0)

        print(f"{server:<40} {timestamp:<20} {cpu:>13.1f}  {disk_r:>10.1f}  {disk_w:>10.1f}  "
              f"{score:>8.2f}  {improve:>8.1f}%")

    print("="*120)

    # Summary stats
    if results:
        avg_score = sum(r.get('final_result', {}).get('score', 0) for r in results) / len(results)
        avg_improve = sum(r.get('improvement_percent', 0) for r in results) / len(results)
        print(f"\nAverage Score: {avg_score:.2f}")
        print(f"Average Improvement: {avg_improve:+.1f}%")

        best = max(results, key=lambda r: r.get('improvement_percent', 0))
        print(f"Best Improvement: {best.get('server', 'Unknown')} ({best.get('improvement_percent', 0):+.1f}%)")

    print("="*120 + "\n")


def print_detailed_comparison(results: List[Dict]):
    """Print detailed metric comparison"""
    print("\n" + "="*100)
    print("DETAILED METRICS COMPARISON")
    print("="*100 + "\n")

    for r in results:
        server = r.get('server', 'Unknown')
        print(f"\n📊 {server}")
        print(f"   Timestamp: {r.get('timestamp', 'Unknown')}")
        print(f"   Mode: {r.get('mode', 'Unknown').upper()}")

        baseline = r.get('baseline', {})
        final = r.get('final_result', {})

        metrics = [
            ('CPU Events/sec', 'cpu_events_per_sec', ''),
            ('Disk Read (MB/s)', 'disk_read_mbps', ''),
            ('Disk Write (MB/s)', 'disk_write_mbps', ''),
            ('Disk IOPS', 'disk_iops', ''),
            ('Memory Available (GB)', 'mem_available_gb', ''),
            ('Load Average', 'load_avg_1min', ''),
            ('Score', 'score', ''),
        ]

        print(f"\n   {'Metric':<25} {'Baseline':<15} {'Final':<15} {'Change':<15}")
        print(f"   {'-'*70}")

        for name, key, unit in metrics:
            base_val = baseline.get(key, 0)
            final_val = final.get(key, 0)

            if base_val > 0:
                change_pct = ((final_val - base_val) / base_val * 100)
                change_str = f"{change_pct:+.1f}%"
            else:
                change_str = "N/A"

            print(f"   {name:<25} {base_val:>13.1f}  {final_val:>13.1f}  {change_str:>13}")

        # Optimizations applied
        opts = r.get('optimizations', [])
        if opts:
            print(f"\n   Applied Optimizations ({len(opts)}):")
            for opt in opts:
                if opt.get('success', False):
                    print(f"      ✅ {opt.get('parameter', 'Unknown')}: "
                          f"{opt.get('old_value', '?')} → {opt.get('new_value', '?')}")

        print()

    print("="*100 + "\n")


def main():
    if len(sys.argv) < 2:
        print("Usage: compare_results.py <result_file1.json> [result_file2.json] ...")
        print("\nExamples:")
        print("  # Compare all results")
        print("  python3 compare_results.py ../results/*.json")
        print()
        print("  # Compare specific servers")
        print("  python3 compare_results.py ../results/server1_*.json ../results/server2_*.json")
        sys.exit(1)

    result_files = sys.argv[1:]
    results = load_results(result_files)

    if not results:
        print("No valid results found!")
        sys.exit(1)

    print(f"\nLoaded {len(results)} result(s)")

    print_comparison_table(results)

    if len(results) <= 10:  # Only show detailed view for reasonable number of results
        print_detailed_comparison(results)


if __name__ == "__main__":
    main()
