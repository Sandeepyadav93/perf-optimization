# Usage Examples - Claude Interface

Real examples of how to use this framework through Claude.

## Example 1: First-Time Optimization

**You:**
> I have a server at app-server-01.example.com that feels slow. Can you optimize it?

**Claude:**
> I'll optimize app-server-01.example.com using balanced mode.
>
> [Runs perf_agent_multi.py automatically]
>
> Creating backup...
> Running baseline benchmarks...
>
> Baseline Performance:
> - CPU: 715 events/sec
> - Disk Read: 118 MB/s
> - Disk Write: 122 MB/s
> - Memory: 52 GB available
> - Score: 43.8
>
> Identified bottlenecks:
> - Low CPU performance
> - Low disk read performance
> - Low disk IOPS (120)
>
> Applying optimizations...
> ✅ vm.dirty_ratio: 20 → 10
> ✅ vm.dirty_background_ratio: 10 → 5
> ✅ vm.vfs_cache_pressure: 100 → 50
> ✅ vm.swappiness: 60 → 10
>
> Re-benchmarking...
>
> Final Performance:
> - CPU: 716 events/sec (+0.1%)
> - Disk Read: 144 MB/s (+22%)
> - Disk Write: 148 MB/s (+21%)
> - Score: 51.2 (+16.9%)
>
> **Total improvement: +16.9%**
>
> Results saved to: results/app-server-01_20260219_150422.json
> Backup available at: ~/perf_backup_20260219_150420.txt
> Restore with: ssh app-server-01 'sudo bash ~/restore_sysctl.sh'

---

## Example 2: Multiple Servers

**You:**
> I need to optimize my web servers: web-01.example.com, web-02.example.com, and web-03.example.com

**Claude:**
> I'll optimize all 3 web servers in parallel.
>
> [Creates temporary server list and runs with --parallel]
>
> Starting parallel optimization...
>
> [web-01.example.com] Baseline score: 44.2
> [web-02.example.com] Baseline score: 43.9
> [web-03.example.com] Baseline score: 45.1
>
> [web-01.example.com] Applying 4 optimizations...
> [web-02.example.com] Applying 4 optimizations...
> [web-03.example.com] Applying 4 optimizations...
>
> [web-01.example.com] ✅ Complete! Final score: 52.8 (+19.5%)
> [web-02.example.com] ✅ Complete! Final score: 52.1 (+18.7%)
> [web-03.example.com] ✅ Complete! Final score: 53.9 (+19.5%)
>
> Fleet Optimization Summary:
>
> | Server         | Baseline | Final | Improvement |
> |----------------|----------|-------|-------------|
> | web-01         | 44.2     | 52.8  | +19.5%     |
> | web-02         | 43.9     | 52.1  | +18.7%     |
> | web-03         | 45.1     | 53.9  | +19.5% 🏆  |
>
> Average improvement: +19.2%
> Best performer: web-03.example.com

---

## Example 3: Testing First (Dry-Run)

**You:**
> Before making any changes, can you show me what would be optimized on prod-db.example.com?

**Claude:**
> I'll run a dry-run analysis on prod-db.example.com.
>
> [Runs with --dry-run flag]
>
> Benchmarking prod-db.example.com...
>
> Current Performance:
> - CPU: 705 events/sec
> - Disk Read: 110 MB/s
> - Disk Write: 115 MB/s
> - Score: 42.1
>
> Identified bottlenecks:
> - Low CPU performance
> - Low disk performance
> - Low disk IOPS (105)
>
> Proposed optimizations (NOT applied - dry run):
> 1. vm.dirty_ratio: 20 → 10
>    Reason: Force more frequent flushes for better I/O
>
> 2. vm.dirty_background_ratio: 10 → 5
>    Reason: Start background writeback earlier
>
> 3. vm.vfs_cache_pressure: 100 → 50
>    Reason: Keep more directory cache for database
>
> 4. vm.swappiness: 60 → 10
>    Reason: Reduce swap, keep DB in RAM
>
> Expected improvement: ~15-20%
>
> No changes made. To apply these optimizations, say:
> "Apply optimizations to prod-db.example.com"

**You:**
> Looks good, apply them.

**Claude:**
> Applying optimizations to prod-db.example.com now...
>
> [Runs without --dry-run]
>
> [Shows actual application and results...]

---

## Example 4: Aggressive Mode for Testing

**You:**
> I have a benchmark server at bench-01.example.com. Optimize it aggressively for maximum performance.

**Claude:**
> I'll use aggressive mode on bench-01.example.com for maximum performance.
>
> [Runs with --mode aggressive]
>
> Baseline: Score 44.5
>
> Applying aggressive optimizations...
> ✅ vm.dirty_ratio: 20 → 5
> ✅ vm.dirty_background_ratio: 10 → 3
> ✅ vm.swappiness: 60 → 1
> ✅ vm.vfs_cache_pressure: 100 → 25
> ✅ I/O Scheduler: bfq → mq-deadline
> ✅ Block Readahead: 256 KB → 4096 KB
> ✅ Queue Depth: 64 → 1024
> ✅ CPU Governor: schedutil → performance
> ✅ Transparent Huge Pages: madvise → always
>
> Final: Score 58.2 (+30.8%)
>
> Note: Aggressive mode uses maximum performance settings.
> Higher power consumption expected.

---

## Example 5: Comparing Results

**You:**
> Show me the optimization results from the last 3 days

**Claude:**
> I'll compare all recent optimization results.
>
> [Runs scripts/compare_results.py on recent JSON files]
>
> Performance Optimization Results (Last 3 Days):
>
> | Server          | Date       | Score | Improve | Mode       |
> |-----------------|------------|-------|---------|------------|
> | web-01          | 2026-02-19 | 52.8  | +19.5%  | balanced   |
> | web-02          | 2026-02-19 | 52.1  | +18.7%  | balanced   |
> | web-03          | 2026-02-19 | 53.9  | +19.5%  | balanced   |
> | db-01           | 2026-02-18 | 55.2  | +22.1%  | balanced   |
> | bench-01        | 2026-02-17 | 58.2  | +30.8%  | aggressive |
>
> Average improvement: +22.1%
> Best result: bench-01 (+30.8% with aggressive mode)

---

## Example 6: Server List File

**You:**
> Optimize all servers in configs/production_fleet.txt

**Claude:**
> I'll optimize all servers from production_fleet.txt.
>
> [Reads file, finds 10 servers]
>
> Found 10 servers in production_fleet.txt.
> Running parallel optimization with 4 workers...
>
> [Shows progress for all 10 servers...]
>
> All 10 servers optimized!
>
> [Shows comparison table...]
>
> Average improvement: +18.3%
> All results saved to results/ directory.

---

## Example 7: Rollback/Restore

**You:**
> The optimization on web-02.example.com caused issues. Restore it to original settings.

**Claude:**
> I'll restore web-02.example.com to its original settings.
>
> [SSHs to server and runs restore script]
>
> Restoring original settings on web-02.example.com...
>
> ✅ vm.dirty_ratio: 10 → 20
> ✅ vm.dirty_background_ratio: 5 → 10
> ✅ vm.vfs_cache_pressure: 50 → 100
> ✅ vm.swappiness: 10 → 60
>
> All settings restored to original values.
> Server is back to baseline configuration.

---

## Example 8: Conservative Mode for Production

**You:**
> I need to optimize prod-api.example.com but it's a critical production server, so be very conservative

**Claude:**
> I'll use conservative mode on prod-api.example.com for safe production optimization.
>
> [Runs with --mode conservative]
>
> Using conservative mode (production-safe, minimal risk)...
>
> Baseline: Score 43.2
>
> Applying conservative optimizations...
> ✅ vm.dirty_ratio: 20 → 15
> ✅ vm.dirty_background_ratio: 10 → 7
> ✅ vm.swappiness: 60 → 30
>
> Final: Score 47.8 (+10.6%)
>
> Conservative mode applied minimal changes for safety.
> For more performance, consider balanced mode after monitoring.

---

## Example 9: Benchmark Only

**You:**
> Just benchmark cache-server.example.com, don't make any changes

**Claude:**
> I'll benchmark cache-server.example.com without making changes.
>
> [Runs with --benchmark-only flag]
>
> Running benchmark...
>
> Performance Metrics:
> - CPU: 722 events/sec
> - Disk Read: 156 MB/s
> - Disk Write: 162 MB/s
> - Disk IOPS: 24,500
> - Memory: 58 GB available (10% used)
> - Load Average: 3.2
> - Score: 62.5
>
> This is a well-performing server!
> No significant bottlenecks detected.
>
> Results saved for future comparison.

---

## Example 10: Follow-Up Questions

**You:**
> Optimize web-server.example.com

**Claude:**
> [Completes optimization showing +18% improvement]

**You:**
> Which specific change gave the most improvement?

**Claude:**
> Based on the optimization results, the most impactful change was:
>
> **I/O Scheduler: bfq → mq-deadline**
>
> This alone improved disk throughput by ~15%:
> - Disk Read: 115 → 145 MB/s (+26%)
> - Disk IOPS: 110 → 24,100 (+21,000%)
>
> The mq-deadline scheduler is better optimized for server workloads
> with high concurrent I/O operations.

---

## Common Patterns

### Pattern 1: Standard Optimization
```
You: "Optimize server.example.com"
Claude: [Runs balanced mode, shows results]
```

### Pattern 2: Mode Specification
```
You: "Conservative optimization on prod-server.example.com"
Claude: [Runs conservative mode]

You: "Aggressive optimization on test-server.example.com"
Claude: [Runs aggressive mode]
```

### Pattern 3: Testing First
```
You: "Test optimization on server.example.com"
Claude: [Runs dry-run, shows proposals]

You: "Apply it"
Claude: [Applies the optimizations]
```

### Pattern 4: Multiple Servers
```
You: "Optimize server1, server2, server3"
Claude: [Creates temp list, runs parallel]

You: "Optimize all servers in myfile.txt"
Claude: [Reads file, runs parallel]
```

### Pattern 5: Results & Analysis
```
You: "Show results"
Claude: [Displays recent results]

You: "Compare all optimizations"
Claude: [Runs comparison script]
```

### Pattern 6: Rollback
```
You: "Restore server.example.com"
Claude: [SSHs and runs restore script]
```

---

## Tips for Best Experience

1. **Be direct**: "Optimize X" works better than "Can you help me optimize X?"

2. **Specify mode when needed**:
   - Production → "Conservative optimization"
   - Testing → "Aggressive optimization"
   - Default → Just "Optimize" (uses balanced)

3. **Use dry-run for safety**: "Test optimization first"

4. **Ask follow-up questions**: Claude has context from the optimization

5. **Compare over time**: "Show me results from last week"

---

## What Claude Does Behind the Scenes

When you say "Optimize server X", Claude:

1. Changes to perf-optimization directory
2. Runs: `python3 agents/perf_agent_multi.py --server X --mode balanced`
3. Monitors execution
4. Parses output
5. Presents results in friendly format
6. Saves results to JSON
7. Provides restore instructions

You don't see the commands - just the results!

---

## Next Steps

- Try your first optimization: "Optimize your-server.example.com"
- Ask questions: "What optimization mode should I use?"
- Review results: "Show me the improvement"
- Compare servers: "Which server performed best?"

Remember: Just talk to Claude naturally. It handles all the technical details!
