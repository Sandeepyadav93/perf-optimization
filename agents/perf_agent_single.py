#!/usr/bin/env python3
"""
Autonomous Performance Engineering Agent
Analyzes, benchmarks, and optimizes Linux servers
"""

import subprocess
import json
import time
import re
from datetime import datetime
from typing import Dict, List, Tuple, Any
from dataclasses import dataclass, asdict


@dataclass
class BenchmarkResult:
    """Store benchmark results"""
    timestamp: str
    cpu_events_per_sec: float
    cpu_iowait: float
    mem_available_gb: float
    mem_used_percent: float
    load_avg_1min: float
    disk_read_mbps: float
    disk_write_mbps: float
    disk_iops: float
    score: float  # Overall performance score


@dataclass
class Optimization:
    """Track applied optimizations"""
    name: str
    category: str
    parameter: str
    old_value: str
    new_value: str
    rationale: str


class PerformanceAgent:
    """Autonomous agent that optimizes server performance"""

    def __init__(self, server: str, user: str = "sandyada"):
        self.server = server
        self.user = user
        self.ssh_base = f"ssh {user}@{server}"
        self.results_history: List[BenchmarkResult] = []
        self.optimizations_applied: List[Optimization] = []
        self.baseline: BenchmarkResult = None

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

    def get_system_info(self) -> Dict[str, Any]:
        """Gather comprehensive system information"""
        print("🔍 Gathering system information...")

        info = {}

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

        # Load average
        output, _ = self.ssh_cmd("uptime")
        if output:
            match = re.search(r'load average: ([\d.]+)', output)
            info['load_avg'] = float(match.group(1)) if match else 0

        # Kernel version
        output, _ = self.ssh_cmd("uname -r")
        info['kernel'] = output

        return info

    def run_cpu_benchmark(self) -> Dict[str, float]:
        """Benchmark CPU using sysbench"""
        print("⚡ Running CPU benchmark (sysbench)...")

        # Run sysbench CPU test - calculate prime numbers
        cmd = "sysbench cpu --cpu-max-prime=20000 --threads=4 --time=10 run 2>&1"
        output, rc = self.ssh_cmd(cmd, timeout=30)

        cpu_events_per_sec = 0.0
        if rc == 0 and output:
            # Parse events per second from sysbench output
            match = re.search(r'events per second:\s+([\d.]+)', output)
            if match:
                cpu_events_per_sec = float(match.group(1))
            else:
                # Try alternative format
                match = re.search(r'total number of events:\s+(\d+)', output)
                if match:
                    events = int(match.group(1))
                    cpu_events_per_sec = events / 10.0  # 10 second test

        return {'cpu_events_per_sec': cpu_events_per_sec}

    def run_disk_benchmark(self) -> Dict[str, float]:
        """Benchmark disk I/O using fio"""
        print("💾 Running disk I/O benchmark (fio)...")

        # Sequential read/write test using fio - use home directory to avoid tmpfs
        fio_cmd = """fio --name=perftest --filename=$HOME/fio_perftest --size=500M --rw=readwrite \
--bs=1M --direct=1 --numjobs=1 --time_based --runtime=10 \
--group_reporting 2>&1; rm -f $HOME/fio_perftest"""

        output, rc = self.ssh_cmd(fio_cmd, timeout=60)

        read_mbps = 0.0
        write_mbps = 0.0
        read_iops = 0.0
        write_iops = 0.0

        if rc == 0 and output:
            # Parse read IOPS and bandwidth from summary lines
            # Format: "READ: bw=114MiB/s (119MB/s), ..."
            read_bw_match = re.search(r'READ:\s+bw=([\d.]+)([KMG])iB/s', output)
            if read_bw_match:
                value = float(read_bw_match.group(1))
                unit = read_bw_match.group(2).upper()
                if unit == 'K':
                    read_mbps = value / 1024
                elif unit == 'M':
                    read_mbps = value
                elif unit == 'G':
                    read_mbps = value * 1024

            # Parse write bandwidth
            write_bw_match = re.search(r'WRITE:\s+bw=([\d.]+)([KMG])iB/s', output)
            if write_bw_match:
                value = float(write_bw_match.group(1))
                unit = write_bw_match.group(2).upper()
                if unit == 'K':
                    write_mbps = value / 1024
                elif unit == 'M':
                    write_mbps = value
                elif unit == 'G':
                    write_mbps = value * 1024

            # Parse IOPS from detailed output lines
            # Format: "read: IOPS=113, BW=..."
            read_iops_match = re.search(r'read:\s+IOPS=([\d.]+)k?', output, re.IGNORECASE)
            if read_iops_match:
                read_iops = float(read_iops_match.group(1))
                # Check if it's in thousands
                if 'k' in output[read_iops_match.start():read_iops_match.end() + 2].lower():
                    read_iops *= 1000

            write_iops_match = re.search(r'write:\s+IOPS=([\d.]+)k?', output, re.IGNORECASE)
            if write_iops_match:
                write_iops = float(write_iops_match.group(1))
                if 'k' in output[write_iops_match.start():write_iops_match.end() + 2].lower():
                    write_iops *= 1000

        # Average IOPS for overall metric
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
        print("\n📊 Running full benchmark suite...")

        # Get current metrics
        metrics = self.get_current_metrics()

        # Run CPU benchmark
        cpu_results = self.run_cpu_benchmark()
        metrics.update(cpu_results)

        # Run disk benchmark
        disk_results = self.run_disk_benchmark()
        metrics.update(disk_results)

        # Calculate overall score (higher is better)
        # Normalize CPU events per second (typically 500-2000 for this test)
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
            bottlenecks.append("Low CPU performance - consider CPU optimizations")

        if result.mem_used_percent > 80:
            bottlenecks.append("High memory usage - memory pressure detected")

        if result.load_avg_1min > 8:  # Assuming 12 cores
            bottlenecks.append("High load average - CPU contention")

        if result.disk_read_mbps < 200:
            bottlenecks.append("Low disk read performance")

        if result.disk_write_mbps < 200:
            bottlenecks.append("Low disk write performance")

        if result.disk_iops > 0 and result.disk_iops < 500:
            bottlenecks.append("Low disk IOPS - I/O scheduler tuning needed")

        if not bottlenecks:
            bottlenecks.append("No significant bottlenecks detected")

        return bottlenecks

    def get_current_sysctl_value(self, param: str) -> str:
        """Get current sysctl parameter value"""
        output, rc = self.ssh_cmd(f"sysctl -n {param} 2>/dev/null")
        return output if rc == 0 else "unknown"

    def propose_optimizations(self, bottlenecks: List[str]) -> List[Optimization]:
        """Propose optimizations based on identified bottlenecks"""
        proposals = []
        seen_params = set()  # Avoid duplicate proposals

        for bottleneck in bottlenecks:
            if "I/O wait" in bottleneck or "disk" in bottleneck.lower() or "IOPS" in bottleneck:
                # Disk I/O optimizations
                if "vm.dirty_ratio" not in seen_params:
                    current = self.get_current_sysctl_value("vm.dirty_ratio")
                    if current != "10":
                        proposals.append(Optimization(
                            name="Reduce dirty page ratio",
                            category="disk_io",
                            parameter="vm.dirty_ratio",
                            old_value=current,
                            new_value="10",
                            rationale="Lower dirty ratio forces more frequent flushes, improving I/O responsiveness"
                        ))
                        seen_params.add("vm.dirty_ratio")

                if "vm.dirty_background_ratio" not in seen_params:
                    current = self.get_current_sysctl_value("vm.dirty_background_ratio")
                    if current != "5":
                        proposals.append(Optimization(
                            name="Reduce background dirty ratio",
                            category="disk_io",
                            parameter="vm.dirty_background_ratio",
                            old_value=current,
                            new_value="5",
                            rationale="Start background writeback earlier to avoid I/O spikes"
                        ))
                        seen_params.add("vm.dirty_background_ratio")

                if "vm.vfs_cache_pressure" not in seen_params:
                    current = self.get_current_sysctl_value("vm.vfs_cache_pressure")
                    if current != "50":
                        proposals.append(Optimization(
                            name="Reduce VFS cache pressure",
                            category="disk_io",
                            parameter="vm.vfs_cache_pressure",
                            old_value=current,
                            new_value="50",
                            rationale="Keep more directory and inode objects in cache for better I/O performance"
                        ))
                        seen_params.add("vm.vfs_cache_pressure")

            if "memory" in bottleneck.lower():
                # Memory optimizations
                if "vm.swappiness" not in seen_params:
                    current = self.get_current_sysctl_value("vm.swappiness")
                    if current != "10":
                        proposals.append(Optimization(
                            name="Reduce swappiness",
                            category="memory",
                            parameter="vm.swappiness",
                            old_value=current,
                            new_value="10",
                            rationale="Reduce swap usage to keep more data in RAM"
                        ))
                        seen_params.add("vm.swappiness")

            if "CPU" in bottleneck or "load" in bottleneck.lower():
                # CPU optimizations
                if "kernel.sched_migration_cost_ns" not in seen_params:
                    current = self.get_current_sysctl_value("kernel.sched_migration_cost_ns")
                    if current != "5000000":
                        proposals.append(Optimization(
                            name="Adjust scheduler migration cost",
                            category="cpu",
                            parameter="kernel.sched_migration_cost_ns",
                            old_value=current,
                            new_value="5000000",
                            rationale="Reduce unnecessary process migrations across CPUs"
                        ))
                        seen_params.add("kernel.sched_migration_cost_ns")

                if "kernel.sched_min_granularity_ns" not in seen_params:
                    current = self.get_current_sysctl_value("kernel.sched_min_granularity_ns")
                    if current != "10000000":
                        proposals.append(Optimization(
                            name="Increase scheduler minimum granularity",
                            category="cpu",
                            parameter="kernel.sched_min_granularity_ns",
                            old_value=current,
                            new_value="10000000",
                            rationale="Reduce context switching overhead for better CPU performance"
                        ))
                        seen_params.add("kernel.sched_min_granularity_ns")

        return proposals

    def apply_optimization(self, opt: Optimization, dry_run: bool = False) -> bool:
        """Apply a single optimization"""
        if dry_run:
            print(f"  [DRY RUN] Would set {opt.parameter} = {opt.new_value}")
            return True

        # Try to apply sysctl parameter
        cmd = f"sudo sysctl -w {opt.parameter}={opt.new_value}"
        output, rc = self.ssh_cmd(cmd)

        if rc != 0:
            print(f"  ❌ Failed to apply {opt.name}: {output}")
            return False

        print(f"  ✅ Applied: {opt.parameter} = {opt.new_value}")
        self.optimizations_applied.append(opt)
        return True

    def print_result(self, result: BenchmarkResult, label: str = ""):
        """Pretty print benchmark results"""
        print(f"\n{'='*60}")
        print(f"  {label}")
        print(f"{'='*60}")
        print(f"  Score:              {result.score:.2f}")
        print(f"  CPU Events/sec:     {result.cpu_events_per_sec:.1f}")
        print(f"  CPU I/O Wait:       {result.cpu_iowait:.1f}%")
        print(f"  Memory Available:   {result.mem_available_gb:.1f} GB")
        print(f"  Memory Used:        {result.mem_used_percent:.1f}%")
        print(f"  Load Average:       {result.load_avg_1min:.2f}")
        print(f"  Disk Read:          {result.disk_read_mbps:.1f} MB/s")
        print(f"  Disk Write:         {result.disk_write_mbps:.1f} MB/s")
        print(f"  Disk IOPS:          {result.disk_iops:.0f}")
        print(f"{'='*60}\n")

    def save_report(self, filename: str = "perf_agent_report.json"):
        """Save optimization report"""
        report = {
            'baseline': asdict(self.baseline) if self.baseline else None,
            'results_history': [asdict(r) for r in self.results_history],
            'optimizations_applied': [asdict(o) for o in self.optimizations_applied],
            'final_score_improvement': 0
        }

        if self.baseline and len(self.results_history) > 0:
            final = self.results_history[-1]
            improvement = ((final.score - self.baseline.score) / self.baseline.score * 100)
            report['final_score_improvement'] = improvement

        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)

        print(f"📄 Report saved to {filename}")

    def run_optimization_cycle(self, max_iterations: int = 3, dry_run: bool = False):
        """Main optimization loop"""
        print(f"\n🤖 Performance Engineering Agent Starting...")
        print(f"🎯 Target Server: {self.user}@{self.server}")
        print(f"🔄 Max Iterations: {max_iterations}")
        print(f"{'🔍 DRY RUN MODE' if dry_run else '⚠️  LIVE MODE - Will apply changes'}\n")

        # Get system info
        sys_info = self.get_system_info()
        print(f"\n💻 System Information:")
        print(f"  CPU: {sys_info.get('cpu_model', 'Unknown')}")
        print(f"  Cores: {sys_info.get('cpu_count', 0)}")
        print(f"  Memory: {sys_info.get('total_mem_gb', 0)} GB")
        print(f"  Kernel: {sys_info.get('kernel', 'Unknown')}")

        # Run baseline benchmark
        print(f"\n{'='*60}")
        print("  BASELINE BENCHMARK")
        print(f"{'='*60}")
        self.baseline = self.run_full_benchmark()
        self.print_result(self.baseline, "Baseline Results")

        # Analyze and iterate
        for iteration in range(max_iterations):
            print(f"\n{'#'*60}")
            print(f"  ITERATION {iteration + 1}/{max_iterations}")
            print(f"{'#'*60}\n")

            # Get latest result
            latest_result = self.results_history[-1]

            # Analyze bottlenecks
            bottlenecks = self.analyze_bottlenecks(latest_result)
            print("🔍 Identified Bottlenecks:")
            for bn in bottlenecks:
                print(f"  • {bn}")

            # Propose optimizations
            print("\n💡 Proposing Optimizations:")
            proposals = self.propose_optimizations(bottlenecks)

            if not proposals:
                print("  ✨ No optimizations needed - system is well tuned!")
                break

            for opt in proposals:
                print(f"\n  📌 {opt.name}")
                print(f"     Parameter: {opt.parameter}")
                print(f"     Change: {opt.old_value} → {opt.new_value}")
                print(f"     Reason: {opt.rationale}")

            # Apply optimizations
            print("\n⚙️  Applying Optimizations:")
            applied_count = 0
            for opt in proposals:
                if self.apply_optimization(opt, dry_run=dry_run):
                    applied_count += 1

            print(f"\n  ✅ Applied {applied_count}/{len(proposals)} optimizations")

            if applied_count == 0 and not dry_run:
                print("  ⚠️  No optimizations could be applied (may need sudo access)")
                break

            # Wait for changes to take effect
            if not dry_run and applied_count > 0:
                print("\n⏳ Waiting 10 seconds for changes to stabilize...")
                time.sleep(10)

            # Run new benchmark
            print(f"\n{'='*60}")
            print(f"  POST-OPTIMIZATION BENCHMARK (Iteration {iteration + 1})")
            print(f"{'='*60}")
            new_result = self.run_full_benchmark()
            self.print_result(new_result, f"Results After Iteration {iteration + 1}")

            # Compare with baseline
            improvement = ((new_result.score - self.baseline.score) / self.baseline.score * 100)
            print(f"📈 Improvement vs Baseline: {improvement:+.2f}%")

            # Check if we should continue
            if len(self.results_history) >= 2:
                prev_result = self.results_history[-2]
                recent_improvement = ((new_result.score - prev_result.score) / prev_result.score * 100)
                print(f"📊 Improvement vs Previous: {recent_improvement:+.2f}%")

                if abs(recent_improvement) < 1.0:
                    print("\n✅ Converged - minimal improvement in last iteration")
                    break

        # Final summary
        print(f"\n\n{'='*60}")
        print("  FINAL SUMMARY")
        print(f"{'='*60}")
        print(f"  Iterations Completed: {min(iteration + 1, max_iterations)}")
        print(f"  Optimizations Applied: {len(self.optimizations_applied)}")

        if self.baseline and len(self.results_history) > 0:
            final = self.results_history[-1]
            total_improvement = ((final.score - self.baseline.score) / self.baseline.score * 100)
            print(f"  Total Improvement: {total_improvement:+.2f}%")
            print(f"\n  Baseline Score: {self.baseline.score:.2f}")
            print(f"  Final Score:    {final.score:.2f}")

        # Save report
        self.save_report()
        print("\n✨ Optimization cycle complete!\n")


if __name__ == "__main__":
    # Configuration
    SERVER = "your-server.example.com"  # Change to your server
    USER = "your-username"  # Change to your SSH username
    MAX_ITERATIONS = 3
    DRY_RUN = True  # Set to False to actually apply changes

    # Create and run agent
    agent = PerformanceAgent(server=SERVER, user=USER)
    agent.run_optimization_cycle(max_iterations=MAX_ITERATIONS, dry_run=DRY_RUN)
