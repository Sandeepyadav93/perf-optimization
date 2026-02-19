# Using Claude as Your Performance Optimization Interface

This framework is designed to work **through Claude** - you don't need to run scripts manually!

## Overview

Instead of remembering commands and managing scripts, simply **tell Claude what you want** and it handles everything automatically.

## Prerequisites

1. **Install Claude Rules** (required for automatic behavior - one-time setup):
   ```bash
   mkdir -p ~/.claude
   cp claude-rules.md ~/.claude/rules
   ```

2. **Install benchmarking tools** on target servers:
   ```bash
   # On each server
   sudo dnf install -y sysbench fio  # Fedora/RHEL
   sudo apt install -y sysbench fio  # Ubuntu/Debian
   ```

3. **Ensure SSH access** to target servers (passwordless recommended)

4. **Optional: Setup alias** for quick access:
   ```bash
   bash scripts/setup_alias.sh
   # Then in any new terminal: just type "perf"
   ```

**Note:** Once Claude rules are installed, they work in ALL future Claude sessions!
See [NEW_SESSION_GUIDE.md](NEW_SESSION_GUIDE.md) for details on new terminal sessions.

## How to Interact with Claude

### Single Server Optimization

**You say:**
> "Optimize server1.example.com"

**Claude does:**
- Runs baseline benchmarks
- Identifies bottlenecks
- Applies balanced optimizations
- Re-benchmarks and shows improvement
- Saves results automatically

---

**You say:**
> "Aggressively optimize server2.example.com for maximum performance"

**Claude does:**
- Uses aggressive mode (max performance settings)
- Shows all changes being made
- Displays before/after metrics

---

**You say:**
> "Benchmark server3.example.com without making changes"

**Claude does:**
- Runs benchmarks only
- Shows current performance metrics
- Saves baseline for future comparison

---

### Multiple Servers

**You say:**
> "Optimize these servers: web1.example.com, web2.example.com, web3.example.com"

**Claude does:**
- Creates temporary server list
- Runs optimizations in parallel
- Generates comparison report
- Shows which server improved most

---

**You say:**
> "Optimize all servers in configs/production_servers.txt"

**Claude does:**
- Reads your server list
- Processes in parallel
- Tracks results per server
- Generates fleet-wide report

---

### Testing & Safety

**You say:**
> "Test optimization on staging-server.example.com without applying changes"

**Claude does:**
- Runs in dry-run mode
- Shows what WOULD be changed
- Displays expected optimizations
- No actual changes made

---

**You say:**
> "Conservative optimization for production-db.example.com"

**Claude does:**
- Uses conservative mode (production-safe)
- Makes minimal, low-risk changes
- Prioritizes stability over max performance

---

### Results & Analysis

**You say:**
> "Compare the results from my last 3 optimizations"

**Claude does:**
- Finds recent result files
- Runs comparison script
- Shows performance trends
- Highlights best configurations

---

**You say:**
> "Show me the performance improvement on server1.example.com"

**Claude does:**
- Finds latest results for that server
- Displays before/after metrics
- Calculates improvement percentages
- Shows which optimizations were applied

---

### Rollback & Restore

**You say:**
> "Restore original settings on server1.example.com"

**Claude does:**
- SSHs to server
- Runs restore script
- Verifies settings reverted
- Confirms restoration

---

**You say:**
> "Restore all servers in configs/test_servers.txt"

**Claude does:**
- Bulk restore script execution
- Parallel restoration
- Verification on each server

---

## Optimization Modes

When you request optimization, you can specify a mode:

### Conservative (Production-Safe)
**Usage:** "Conservative optimization on prod-server.example.com"
- Minimal risk changes
- 5-10% improvement expected
- Safe for production systems

### Balanced (Default)
**Usage:** "Optimize dev-server.example.com"
- Moderate optimizations
- 10-20% improvement expected
- Good for most use cases
- **This is the default if you don't specify a mode**

### Aggressive (Maximum Performance)
**Usage:** "Aggressive optimization on benchmark-server.example.com"
- Maximum performance settings
- 20-40% improvement possible
- Higher resource usage
- Best for testing/benchmarking

## Example Conversations

### Example 1: Quick Optimization

**You:**
> I need to optimize app-server-01.example.com

**Claude:**
> I'll optimize app-server-01.example.com using balanced mode.
>
> [Runs benchmarks...]
>
> Baseline performance:
> - CPU: 720 events/sec
> - Disk Read: 115 MB/s
> - Disk Write: 120 MB/s
> - Score: 45.2
>
> Identified bottlenecks:
> - Low disk read performance
> - Low disk IOPS
>
> Applying optimizations...
> ✅ vm.dirty_ratio: 20 → 10
> ✅ vm.dirty_background_ratio: 10 → 5
> ✅ vm.vfs_cache_pressure: 100 → 50
>
> [Re-benchmarking...]
>
> Final performance:
> - CPU: 722 events/sec (+0.3%)
> - Disk Read: 142 MB/s (+23%)
> - Disk Write: 145 MB/s (+21%)
> - Score: 52.8 (+16.8%)
>
> Total improvement: +16.8%
> Results saved to: results/app-server-01_20260219_143022.json

---

### Example 2: Fleet Optimization

**You:**
> Optimize all web servers in configs/web_fleet.txt in parallel

**Claude:**
> I'll optimize 5 servers from web_fleet.txt in parallel mode.
>
> [web-01] Starting optimization...
> [web-02] Starting optimization...
> [web-03] Starting optimization...
> [web-04] Starting optimization...
> [web-05] Starting optimization...
>
> [Shows progress for each server...]
>
> Fleet Optimization Complete!
>
> Comparison Report:
> Server          Baseline    Final    Improvement
> web-01.ex.com   44.2       52.1     +17.9%
> web-02.ex.com   43.8       51.5     +17.6%
> web-03.ex.com   45.1       53.2     +18.0% 🏆
> web-04.ex.com   44.5       52.8     +18.7%
> web-05.ex.com   43.2       50.9     +17.8%
>
> Average improvement: +18.0%
> Best performer: web-03.ex.com (+18.0%)

---

### Example 3: Testing Before Applying

**You:**
> I want to see what would be optimized on db-server.example.com without applying changes

**Claude:**
> Running dry-run optimization on db-server.example.com...
>
> [Benchmarks...]
>
> Baseline: Score 42.3
>
> Proposed optimizations (would apply in live mode):
> - vm.dirty_ratio: 20 → 10
> - vm.swappiness: 60 → 10
> - I/O Scheduler: bfq → mq-deadline
>
> Expected improvement: ~15-20%
>
> No changes made (dry-run mode).
> To apply these changes, say: "Apply optimizations to db-server.example.com"

---

## Advanced Usage

### Custom Parameters

**You say:**
> "Optimize server.example.com but only focus on disk I/O"

**Claude:**
- Analyzes disk performance specifically
- Applies only disk-related optimizations
- Skips CPU/memory tuning

---

### Continuous Monitoring

**You say:**
> "Benchmark server.example.com every hour and alert me if performance drops below baseline"

**Claude:**
- Sets up monitoring (could use cron)
- Tracks performance over time
- Alerts on degradation

---

### Historical Analysis

**You say:**
> "Show me the performance trend for server1.example.com over the last week"

**Claude:**
- Finds all result files for that server
- Plots performance over time
- Identifies when changes were made

---

## What Claude Does Automatically

When you request optimization, Claude:

1. ✅ **Navigates** to perf-optimization directory
2. ✅ **Runs** appropriate agent with correct parameters
3. ✅ **Monitors** execution and progress
4. ✅ **Captures** all output and results
5. ✅ **Analyzes** performance improvements
6. ✅ **Generates** comparison reports
7. ✅ **Saves** results in JSON format
8. ✅ **Summarizes** outcomes for you

You don't need to:
- ❌ Remember script locations
- ❌ Know command syntax
- ❌ Parse JSON output
- ❌ Calculate percentages
- ❌ Generate reports manually

## Common Phrases

Here are natural ways to request optimization:

### Optimization
- "Optimize server X"
- "Tune performance on server X"
- "Improve performance of server X"
- "Make server X faster"
- "Apply performance optimizations to server X"

### Benchmarking
- "Benchmark server X"
- "Test performance of server X"
- "Check server X performance"
- "How fast is server X?"
- "Measure server X baseline"

### Multiple Servers
- "Optimize servers X, Y, and Z"
- "Tune all servers in file.txt"
- "Benchmark the entire fleet"
- "Compare performance across all servers"

### Modes
- "Aggressively optimize..." (aggressive mode)
- "Safely optimize..." (conservative mode)
- "Test optimization on..." (dry-run mode)

### Results
- "Show me the results"
- "Compare all optimizations"
- "What's the improvement?"
- "Which server performed best?"

### Rollback
- "Restore server X"
- "Undo changes on server X"
- "Revert server X to original settings"

## Tips for Best Results

1. **Be specific about servers**: Use full hostnames
2. **Specify mode if needed**: "conservative", "balanced", "aggressive"
3. **Ask for dry-run first** if unsure: "Test optimization first"
4. **Review results**: "Show me the detailed results"
5. **Track over time**: Save and compare results periodically

## Troubleshooting

If Claude doesn't automatically run the optimization:

1. **Check Claude Rules are installed**:
   ```bash
   cat ~/.claude/rules | head -20
   ```

2. **Be explicit in your request**:
   - Instead of: "Can you optimize server X?"
   - Say: "Optimize server X"

3. **Make sure you're in the repository directory**:
   ```bash
   cd ~/perf-optimization
   ```

4. **Verify agents are executable**:
   ```bash
   ls -la agents/perf_agent_multi.py
   ```

## Manual Mode (If Needed)

If you ever need to run commands manually (e.g., debugging):

**You can ask:**
> "Show me the command to optimize server X"

**Claude will provide** the command without executing it:
```bash
python3 agents/perf_agent_multi.py --server server.example.com --mode balanced
```

But normally, you should just let Claude handle everything!

---

## Summary

**Instead of this:**
```bash
cd /home/user/perf-optimization/agents
python3 perf_agent_multi.py --server myserver.com --mode balanced
python3 ../scripts/compare_results.py ../results/*.json
```

**Just say this:**
> "Optimize myserver.com and show me the results"

That's it! Claude does the rest. 🚀

---

**Next Steps:**
1. Install Claude rules: See [CLAUDE_RULES_SETUP.md](CLAUDE_RULES_SETUP.md)
2. Try your first optimization: "Optimize your-server.example.com"
3. Review results: "Show me the improvement"
