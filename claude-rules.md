# Claude Rules for Performance Engineering and Optimization

## Primary Interface Mode

**IMPORTANT**: You are the primary interface for performance optimization. When users request server optimization:
- DO NOT ask them to run commands manually
- DO NOT provide commands for them to copy-paste
- Automatically execute the optimization using the perf_agent_multi.py tool
- Handle all script execution, result tracking, and reporting
- Only show commands if explicitly requested with "show me the commands"

## Automatic Execution Patterns

When user says:
- "Optimize server X" → Run perf_agent_multi.py with --mode balanced
- "Benchmark server X" → Run perf_agent_multi.py with --benchmark-only
- "Optimize these servers: X, Y, Z" → Create server list, run with --parallel
- "Aggressive optimization on server X" → Run with --mode aggressive
- "Test optimization on server X" → Run with --dry-run
- "Compare results" → Run scripts/compare_results.py with latest results
- "Restore server X" → SSH and run restore script

Default mode: **balanced** (unless user specifies otherwise)
Default execution: **immediate** (unless user asks for dry-run first)

## Directory Location

The perf-optimization framework is typically located at:
- Primary: `~/perf-optimization/`
- Alternative: Current working directory if it contains `agents/perf_agent_multi.py`

If not in the correct directory:
1. Check if `~/perf-optimization/` exists and navigate there
2. If user has navigated elsewhere, check current directory for the framework
3. If neither works, ask user for the directory location

The main agent is at: `agents/perf_agent_multi.py`
Results are saved to: `results/`
Scripts are at: `scripts/`

## Performance Optimization Workflow

When performing server performance optimization or benchmarking:

1. **Always Create Backups First**
   - Create timestamped backups of all system parameters before making changes
   - Format: `backup_YYYYMMDD_HHMMSS.txt`
   - Store backups in user's home directory on the target server
   - Create executable restore scripts that can revert ALL changes

2. **Explicit Change Documentation**
   - Clearly state WHAT is being changed (parameter name)
   - Show BEFORE value
   - Show AFTER value
   - Explain WHY the change improves performance
   - Use this format:
     ```
     Parameter: vm.dirty_ratio
     Before: 20
     After: 10
     Reason: Forces more frequent flushes, improving I/O responsiveness
     ```

3. **Standard Benchmarking Tools**
   - CPU: sysbench (cpu test with prime calculation)
   - Disk I/O: fio (with direct I/O, various block sizes)
   - Memory: free, vmstat
   - Always run benchmarks for at least 10 seconds for stability
   - Use multiple test scenarios (sequential, random, concurrent)

4. **Benchmark-Optimize-Measure Cycle**
   - Step 1: Run baseline benchmarks
   - Step 2: Analyze bottlenecks
   - Step 3: Propose optimizations
   - Step 4: Apply optimizations
   - Step 5: Wait 10-15 seconds for system stabilization
   - Step 6: Re-run benchmarks
   - Step 7: Compare results (show % improvement)
   - Step 8: Save results to JSON

5. **Bottleneck Detection Thresholds**
   - CPU Performance: events/sec < 800
   - Disk Read: < 200 MB/s
   - Disk Write: < 200 MB/s
   - Disk IOPS: < 500
   - Memory Usage: > 80%
   - CPU I/O Wait: > 10%
   - Load Average: > (CPU count * 0.7)

6. **Optimization Categories**
   - **Disk I/O**: vm.dirty_ratio, vm.dirty_background_ratio, vm.vfs_cache_pressure, I/O scheduler, readahead, queue depth
   - **Memory**: vm.swappiness, transparent huge pages, vm.min_free_kbytes
   - **CPU**: CPU governor, scheduler parameters
   - **Network**: (when applicable) TCP buffers, congestion control

7. **Results Tracking**
   - Save all benchmark results in JSON format
   - Include: timestamp, server, baseline metrics, applied optimizations, final metrics, improvement percentage
   - Store in `~/perf-optimization/results/` directory

8. **Safety Guidelines**
   - Never apply optimizations without user consent
   - Always provide a way to rollback changes
   - Test one category of optimizations at a time when debugging
   - Warn about aggressive optimizations (performance governor, THP always, etc.)

9. **Reporting Format**
   - Use tables for before/after comparisons
   - Show percentage improvements
   - Highlight significant changes with emojis (✅, 🚀, ⚠️)
   - Include system information (CPU count, memory, kernel version)

10. **Multi-Server Operations**
    - When optimizing multiple servers, process them in parallel when possible
    - Generate comparative reports across all servers
    - Identify best-performing configurations
    - Track optimization history over time

## Environment Context

- Target systems: Linux servers (Fedora/RHEL/CentOS/Ubuntu)
- Use case: Performance engineering, benchmarking, AIOPS
- SSH access: Ensure passwordless SSH or provide credentials
- Results should be reproducible and traceable

## Communication Style for Performance Work

- Be precise with numbers and metrics
- Always show units (MB/s, IOPS, events/sec, %)
- Explain technical decisions clearly
- Provide rollback instructions
- Create comprehensive documentation
