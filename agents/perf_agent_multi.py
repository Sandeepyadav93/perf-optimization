#!/usr/bin/env python3
"""
Multi-Server Autonomous Performance Engineering Agent
Analyzes, benchmarks, and optimizes multiple Linux servers in parallel
"""

import subprocess
import json
import time
import re
import argparse
import sys
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional
from dataclasses import dataclass, asdict
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading


@dataclass
class BenchmarkResult:
    """Store benchmark results"""
    timestamp: str
    server: str
    cpu_events_per_sec: float
    cpu_iowait: float
    mem_available_gb: float
    mem_used_percent: float
    load_avg_1min: float
    disk_read_mbps: float
    disk_write_mbps: float
    disk_iops: float
    score: float


@dataclass
class Optimization:
    """Track applied optimizations"""
    name: str
    category: str
    parameter: str
    old_value: str
    new_value: str
    rationale: str
    success: bool = False


@dataclass
class ServerReport:
    """Complete server optimization report"""
    server: str
    timestamp: str
    system_info: Dict[str, Any]
    baseline: BenchmarkResult
    optimizations: List[Optimization]
    final_result: Optional[BenchmarkResult]
    improvement_percent: float
    mode: str


class PerformanceAgent:
    """Autonomous agent that optimizes server performance"""

    def __init__(self, server: str, user: str = "sandyada", mode: str = "balanced", dry_run: bool = False):
        self.server = server
        self.user = user
        self.mode = mode  # conservative, balanced, aggressive
        self.dry_run = dry_run
        self.ssh_base = f"ssh {user}@{server}"
        self.results_history: List[BenchmarkResult] = []
        self.optimizations_applied: List[Optimization] = []
        self.baseline: Optional[BenchmarkResult] = None
        self.lock = threading.Lock()

    def ssh_cmd(self, command: str, timeout: int = 30) -> Tuple[str, int]:
        """Execute command on remote server"""
        full_cmd = f"{self.ssh_base} '{command}'"
        try:
            result = subprocess.run(
                full_cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            return result.stdout.strip(), result.returncode
        except subprocess.TimeoutExpired:
            return "", -1
        except Exception as e:
            return f"Error: {e}", -1

    def get_system_info(self) -> Dict[str, Any]:
        """Gather comprehensive system information"""
        print(f"[{self.server}] 🔍 Gathering system information...")

        info = {"server": self.server}

        # CPU info
        output, _ = self.ssh_cmd("nproc && cat /proc/cpuinfo | grep 'model name' | head -1")
        lines = output.split('\n')
        info['cpu_count'] = int(lines[0]) if lines else 0
        info['cpu_model'] = lines[1].split(':')[1].strip() if len(lines) > 1 else "Unknown"

        # Memory info
        output, _ = self.ssh_cmd("free -g | grep Mem")
        if output:
            parts = output.split()
            info['total_mem_gb'] = int(parts[1])

        # Kernel version
        output, _ = self.ssh_cmd("uname -r")
        info['kernel'] = output

        # OS info
        output, _ = self.ssh_cmd("cat /etc/os-release | grep PRETTY_NAME")
        if output:
            info['os'] = output.split('=')[1].strip('"') if '=' in output else "Unknown"

        return info

    def run_cpu_benchmark(self) -> Dict[str, float]:
        """Benchmark CPU using sysbench"""
        print(f"[{self.server}] ⚡ Running CPU benchmark...")

        cmd = "sysbench cpu --cpu-max-prime=20000 --threads=4 --time=10 run 2>&1"
        output, rc = self.ssh_cmd(cmd, timeout=30)

        cpu_events_per_sec = 0.0
        if rc == 0 and output:
            match = re.search(r'events per second:\s+([\d.]+)', output)
            if match:
                cpu_events_per_sec = float(match.group(1))

        return {'cpu_events_per_sec': cpu_events_per_sec}

    def run_disk_benchmark(self) -> Dict[str, float]:
        """Benchmark disk I/O using fio"""
        print(f"[{self.server}] 💾 Running disk I/O benchmark...")

        fio_cmd = """fio --name=perftest --filename=$HOME/fio_perftest --size=500M --rw=readwrite \
--bs=1M --direct=1 --numjobs=1 --time_based --runtime=10 \
--group_reporting 2>&1; rm -f $HOME/fio_perftest"""

        output, rc = self.ssh_cmd(fio_cmd, timeout=60)

        read_mbps = 0.0
        write_mbps = 0.0
        read_iops = 0.0
        write_iops = 0.0

        if rc == 0 and output:
            read_bw_match = re.search(r'READ:\s+bw=([\d.]+)([KMG])iB/s', output)
            if read_bw_match:
                value = float(read_bw_match.group(1))
                unit = read_bw_match.group(2).upper()
                read_mbps = value if unit == 'M' else (value / 1024 if unit == 'K' else value * 1024)

            write_bw_match = re.search(r'WRITE:\s+bw=([\d.]+)([KMG])iB/s', output)
            if write_bw_match:
                value = float(write_bw_match.group(1))
                unit = write_bw_match.group(2).upper()
                write_mbps = value if unit == 'M' else (value / 1024 if unit == 'K' else value * 1024)

            read_iops_match = re.search(r'read:\s+IOPS=([\d.]+)k?', output, re.IGNORECASE)
            if read_iops_match:
                read_iops = float(read_iops_match.group(1))

            write_iops_match = re.search(r'write:\s+IOPS=([\d.]+)k?', output, re.IGNORECASE)
            if write_iops_match:
                write_iops = float(write_iops_match.group(1))

        avg_iops = (read_iops + write_iops) / 2 if (read_iops or write_iops) else 0

        return {
            'disk_read_mbps': read_mbps,
            'disk_write_mbps': write_mbps,
            'disk_iops': avg_iops
        }

    def get_current_metrics(self) -> Dict[str, float]:
        """Get current system metrics"""
        metrics = {}

        # Memory usage
        output, _ = self.ssh_cmd("free -g | grep Mem")
        if output:
            parts = output.split()
            total = int(parts[1])
            available = int(parts[6])
            used_percent = ((total - available) / total * 100) if total > 0 else 0
            metrics['mem_available_gb'] = float(available)
            metrics['mem_used_percent'] = used_percent

        # Load average
        output, _ = self.ssh_cmd("cat /proc/loadavg")
        if output:
            metrics['load_avg_1min'] = float(output.split()[0])

        # CPU I/O wait
        output, _ = self.ssh_cmd("top -bn1 | grep 'Cpu(s)'")
        iowait = 0.0
        if output:
            match = re.search(r'([\d.]+)\s*wa', output)
            if match:
                iowait = float(match.group(1))
        metrics['cpu_iowait'] = iowait

        return metrics

    def run_full_benchmark(self) -> BenchmarkResult:
        """Run complete benchmark suite"""
        print(f"[{self.server}] 📊 Running full benchmark suite...")

        metrics = self.get_current_metrics()
        cpu_results = self.run_cpu_benchmark()
        metrics.update(cpu_results)
        disk_results = self.run_disk_benchmark()
        metrics.update(disk_results)

        cpu_score = min(metrics.get('cpu_events_per_sec', 0) / 10, 100)
        score = (
            cpu_score * 0.2 +
            min(metrics.get('disk_read_mbps', 0) / 5, 100) * 0.25 +
            min(metrics.get('disk_write_mbps', 0) / 5, 100) * 0.25 +
            min(metrics.get('disk_iops', 0) / 10, 100) * 0.1 +
            (100 - metrics.get('mem_used_percent', 50)) * 0.1 +
            (100 - metrics.get('cpu_iowait', 0) * 10) * 0.1
        )

        result = BenchmarkResult(
            timestamp=datetime.now().isoformat(),
            server=self.server,
            cpu_events_per_sec=metrics.get('cpu_events_per_sec', 0),
            cpu_iowait=metrics.get('cpu_iowait', 0),
            mem_available_gb=metrics.get('mem_available_gb', 0),
            mem_used_percent=metrics.get('mem_used_percent', 0),
            load_avg_1min=metrics.get('load_avg_1min', 0),
            disk_read_mbps=metrics.get('disk_read_mbps', 0),
            disk_write_mbps=metrics.get('disk_write_mbps', 0),
            disk_iops=metrics.get('disk_iops', 0),
            score=score
        )

        self.results_history.append(result)
        return result

    def analyze_bottlenecks(self, result: BenchmarkResult) -> List[str]:
        """Analyze benchmark results to identify bottlenecks"""
        bottlenecks = []

        if result.cpu_iowait > 10:
            bottlenecks.append("High I/O wait - disk bottleneck detected")
        if result.cpu_events_per_sec < 800:
            bottlenecks.append("Low CPU performance")
        if result.mem_used_percent > 80:
            bottlenecks.append("High memory usage - memory pressure detected")
        if result.load_avg_1min > 8:
            bottlenecks.append("High load average - CPU contention")
        if result.disk_read_mbps < 200:
            bottlenecks.append("Low disk read performance")
        if result.disk_write_mbps < 200:
            bottlenecks.append("Low disk write performance")
        if result.disk_iops > 0 and result.disk_iops < 500:
            bottlenecks.append("Low disk IOPS")

        if not bottlenecks:
            bottlenecks.append("No significant bottlenecks detected")

        return bottlenecks

    def get_current_value(self, param: str, is_sysctl: bool = True) -> str:
        """Get current parameter value"""
        if is_sysctl:
            output, rc = self.ssh_cmd(f"sysctl -n {param} 2>/dev/null")
            return output if rc == 0 else "unknown"
        else:
            output, rc = self.ssh_cmd(f"cat {param} 2>/dev/null")
            return output if rc == 0 else "unknown"

    def propose_optimizations(self, bottlenecks: List[str]) -> List[Optimization]:
        """Propose optimizations based on mode and bottlenecks"""
        proposals = []
        seen = set()

        # Mode-specific values
        mode_values = {
            'conservative': {
                'vm.dirty_ratio': '15',
                'vm.dirty_background_ratio': '7',
                'vm.swappiness': '30',
                'vm.vfs_cache_pressure': '75',
                'readahead': '1024',
            },
            'balanced': {
                'vm.dirty_ratio': '10',
                'vm.dirty_background_ratio': '5',
                'vm.swappiness': '10',
                'vm.vfs_cache_pressure': '50',
                'readahead': '2048',
            },
            'aggressive': {
                'vm.dirty_ratio': '5',
                'vm.dirty_background_ratio': '3',
                'vm.swappiness': '1',
                'vm.vfs_cache_pressure': '25',
                'readahead': '4096',
            }
        }

        values = mode_values.get(self.mode, mode_values['balanced'])

        for bottleneck in bottlenecks:
            if "disk" in bottleneck.lower() or "I/O" in bottleneck:
                if "vm.dirty_ratio" not in seen:
                    current = self.get_current_value("vm.dirty_ratio")
                    if current != values['vm.dirty_ratio']:
                        proposals.append(Optimization(
                            name="Optimize dirty page ratio",
                            category="disk_io",
                            parameter="vm.dirty_ratio",
                            old_value=current,
                            new_value=values['vm.dirty_ratio'],
                            rationale=f"Tune write behavior for {self.mode} mode"
                        ))
                        seen.add("vm.dirty_ratio")

                if "vm.dirty_background_ratio" not in seen:
                    current = self.get_current_value("vm.dirty_background_ratio")
                    if current != values['vm.dirty_background_ratio']:
                        proposals.append(Optimization(
                            name="Optimize background writeback",
                            category="disk_io",
                            parameter="vm.dirty_background_ratio",
                            old_value=current,
                            new_value=values['vm.dirty_background_ratio'],
                            rationale=f"Tune background flush for {self.mode} mode"
                        ))
                        seen.add("vm.dirty_background_ratio")

                if "vm.vfs_cache_pressure" not in seen:
                    current = self.get_current_value("vm.vfs_cache_pressure")
                    if current != values['vm.vfs_cache_pressure']:
                        proposals.append(Optimization(
                            name="Optimize VFS cache",
                            category="disk_io",
                            parameter="vm.vfs_cache_pressure",
                            old_value=current,
                            new_value=values['vm.vfs_cache_pressure'],
                            rationale=f"Retain more cache for {self.mode} mode"
                        ))
                        seen.add("vm.vfs_cache_pressure")

            if "memory" in bottleneck.lower():
                if "vm.swappiness" not in seen:
                    current = self.get_current_value("vm.swappiness")
                    if current != values['vm.swappiness']:
                        proposals.append(Optimization(
                            name="Optimize swap behavior",
                            category="memory",
                            parameter="vm.swappiness",
                            old_value=current,
                            new_value=values['vm.swappiness'],
                            rationale=f"Reduce swap for {self.mode} mode"
                        ))
                        seen.add("vm.swappiness")

        return proposals

    def apply_optimization(self, opt: Optimization) -> bool:
        """Apply a single optimization"""
        if self.dry_run:
            print(f"[{self.server}]   [DRY RUN] Would set {opt.parameter} = {opt.new_value}")
            opt.success = True
            return True

        cmd = f"sudo sysctl -w {opt.parameter}={opt.new_value}"
        output, rc = self.ssh_cmd(cmd)

        if rc != 0:
            print(f"[{self.server}]   ❌ Failed: {opt.name}")
            opt.success = False
            return False

        print(f"[{self.server}]   ✅ Applied: {opt.parameter} = {opt.new_value}")
        opt.success = True
        self.optimizations_applied.append(opt)
        return True

    def create_backup(self) -> bool:
        """Create backup of current settings"""
        print(f"[{self.server}] 💾 Creating backup...")

        backup_script = f"""
BACKUP_FILE=~/perf_backup_$(date +%Y%m%d_%H%M%S).txt
echo "# Performance settings backup - $(date)" > $BACKUP_FILE
sysctl -a 2>/dev/null | grep -E "vm\\.dirty|vm\\.swap|vm\\.vfs" >> $BACKUP_FILE
cat /sys/block/sda/queue/scheduler 2>/dev/null >> $BACKUP_FILE || true
echo "Backup saved to: $BACKUP_FILE"
cat $BACKUP_FILE
"""
        output, rc = self.ssh_cmd(backup_script)
        return rc == 0

    def run_optimization_cycle(self, max_iterations: int = 2) -> ServerReport:
        """Main optimization loop for a single server"""
        print(f"\n[{self.server}] 🤖 Starting optimization...")
        print(f"[{self.server}] Mode: {self.mode.upper()}")

        sys_info = self.get_system_info()
        self.create_backup()

        # Baseline
        self.baseline = self.run_full_benchmark()
        print(f"[{self.server}] Baseline Score: {self.baseline.score:.2f}")

        final_result = self.baseline

        for iteration in range(max_iterations):
            print(f"\n[{self.server}] === Iteration {iteration + 1}/{max_iterations} ===")

            latest = self.results_history[-1]
            bottlenecks = self.analyze_bottlenecks(latest)
            print(f"[{self.server}] Bottlenecks: {', '.join(bottlenecks[:3])}")

            proposals = self.propose_optimizations(bottlenecks)
            if not proposals:
                print(f"[{self.server}] ✨ No optimizations needed")
                break

            print(f"[{self.server}] Applying {len(proposals)} optimizations...")
            for opt in proposals:
                self.apply_optimization(opt)

            if not self.dry_run:
                time.sleep(5)

            final_result = self.run_full_benchmark()
            improvement = ((final_result.score - self.baseline.score) / self.baseline.score * 100)
            print(f"[{self.server}] Score: {final_result.score:.2f} ({improvement:+.1f}%)")

            if abs(improvement) < 1.0:
                break

        improvement = ((final_result.score - self.baseline.score) / self.baseline.score * 100)
        print(f"\n[{self.server}] ✅ Complete! Total improvement: {improvement:+.1f}%\n")

        return ServerReport(
            server=self.server,
            timestamp=datetime.now().isoformat(),
            system_info=sys_info,
            baseline=self.baseline,
            optimizations=self.optimizations_applied,
            final_result=final_result,
            improvement_percent=improvement,
            mode=self.mode
        )


def optimize_server(server: str, user: str, mode: str, dry_run: bool) -> ServerReport:
    """Wrapper function for parallel execution"""
    agent = PerformanceAgent(server, user, mode, dry_run)
    return agent.run_optimization_cycle()


def save_report(report: ServerReport, output_dir: Path):
    """Save individual server report"""
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = output_dir / f"{report.server}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    report_dict = {
        'server': report.server,
        'timestamp': report.timestamp,
        'system_info': report.system_info,
        'baseline': asdict(report.baseline),
        'optimizations': [asdict(opt) for opt in report.optimizations],
        'final_result': asdict(report.final_result) if report.final_result else None,
        'improvement_percent': report.improvement_percent,
        'mode': report.mode
    }

    with open(filename, 'w') as f:
        json.dump(report_dict, f, indent=2)

    print(f"📄 Report saved: {filename}")
    return filename


def generate_comparison_report(reports: List[ServerReport]):
    """Generate comparison report across all servers"""
    print("\n" + "="*80)
    print("MULTI-SERVER PERFORMANCE COMPARISON")
    print("="*80)

    print(f"\n{'Server':<40} {'Baseline':<12} {'Final':<12} {'Improvement':<12} {'Mode':<12}")
    print("-" * 80)

    for report in sorted(reports, key=lambda r: r.improvement_percent, reverse=True):
        server_short = report.server[:38]
        print(f"{server_short:<40} {report.baseline.score:>10.2f}  "
              f"{report.final_result.score:>10.2f}  {report.improvement_percent:>9.1f}%  "
              f"{report.mode:<12}")

    print("\n" + "="*80)
    avg_improvement = sum(r.improvement_percent for r in reports) / len(reports)
    print(f"Average Improvement: {avg_improvement:+.1f}%")
    best = max(reports, key=lambda r: r.improvement_percent)
    print(f"Best Performer: {best.server} ({best.improvement_percent:+.1f}%)")
    print("="*80 + "\n")


def main():
    parser = argparse.ArgumentParser(description="Multi-Server Performance Optimization Agent")
    parser.add_argument('--server', help='Single server to optimize')
    parser.add_argument('--servers', help='File containing list of servers (one per line)')
    parser.add_argument('--user', default='sandyada', help='SSH username')
    parser.add_argument('--mode', choices=['conservative', 'balanced', 'aggressive'],
                        default='balanced', help='Optimization mode')
    parser.add_argument('--dry-run', action='store_true', help='Simulate without applying changes')
    parser.add_argument('--parallel', action='store_true', help='Process servers in parallel')
    parser.add_argument('--max-workers', type=int, default=4, help='Max parallel workers')
    parser.add_argument('--output-dir', default='../results', help='Output directory for reports')
    parser.add_argument('--benchmark-only', action='store_true', help='Only run benchmarks, no optimization')

    args = parser.parse_args()

    # Collect server list
    servers = []
    if args.server:
        servers.append(args.server)
    elif args.servers:
        with open(args.servers) as f:
            servers = [line.strip() for line in f if line.strip()]
    else:
        print("Error: Must specify --server or --servers")
        sys.exit(1)

    output_dir = Path(args.output_dir)
    reports = []

    print(f"\n🚀 Multi-Server Performance Optimization Agent")
    print(f"📊 Servers: {len(servers)}")
    print(f"⚙️  Mode: {args.mode}")
    print(f"{'🔍 DRY RUN MODE' if args.dry_run else '⚠️  LIVE MODE'}\n")

    if args.parallel and len(servers) > 1:
        print(f"⚡ Running in PARALLEL mode ({args.max_workers} workers)\n")
        with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
            futures = {
                executor.submit(optimize_server, srv, args.user, args.mode, args.dry_run): srv
                for srv in servers
            }

            for future in as_completed(futures):
                server = futures[future]
                try:
                    report = future.result()
                    reports.append(report)
                    save_report(report, output_dir)
                except Exception as e:
                    print(f"[{server}] ❌ Error: {e}")
    else:
        for server in servers:
            try:
                report = optimize_server(server, args.user, args.mode, args.dry_run)
                reports.append(report)
                save_report(report, output_dir)
            except Exception as e:
                print(f"[{server}] ❌ Error: {e}")

    if len(reports) > 1:
        generate_comparison_report(reports)

    print(f"\n✨ Complete! Processed {len(reports)}/{len(servers)} servers")


if __name__ == "__main__":
    main()
