# Performance Optimization Framework

Autonomous performance engineering and optimization system for Linux servers.

## 🚀 Quick Navigation

- **NEW! Claude Interface**: [CLAUDE_INTERFACE.md](CLAUDE_INTERFACE.md) - **Recommended way to use this framework**
- **New Users**: Start with [GETTING_STARTED.md](GETTING_STARTED.md) for complete setup
- **Claude Rules Setup**: See [CLAUDE_RULES_SETUP.md](CLAUDE_RULES_SETUP.md) - Required for Claude interface
- **Quick Reference**: See [docs/quick_start.md](docs/quick_start.md)
- **Optimization Guide**: Read [docs/optimization_guide.md](docs/optimization_guide.md)
- **Hackathon Demo**: Check [HACKATHON_GUIDE.md](HACKATHON_GUIDE.md)

## Overview

Autonomous performance engineering system that works **through Claude** - just tell Claude what you want!

**Instead of running scripts manually:**
```bash
python3 perf_agent_multi.py --server myserver.com --mode balanced
```

**Simply say to Claude:**
> "Optimize myserver.com"

Claude handles everything: benchmarking, optimization, result tracking, and reporting.

### Features

This framework provides:
- **Claude Interface**: Natural language control (recommended)
- **Autonomous Optimization**: AI-driven bottleneck detection and tuning
- **Multi-Server Support**: Parallel optimization across your fleet
- **Result Tracking**: Automatic JSON logging and comparison reports
- **Safety Features**: Backups, dry-run mode, rollback scripts
- **Three Modes**: Conservative, balanced, and aggressive optimization

## Directory Structure

```
perf-optimization/
├── agents/          # Autonomous performance agents
├── results/         # Benchmark results and optimization reports (JSON)
├── scripts/         # Backup, restore, and utility scripts
├── playbooks/       # Automation playbooks (Ansible, etc.)
├── configs/         # Server configurations and optimization profiles
└── docs/            # Documentation and guides
```

## Quick Start

### Recommended: Using Claude Interface

1. **Install Claude Rules** (one-time setup):
   ```bash
   mkdir -p ~/.claude
   cp claude-rules.md ~/.claude/rules
   ```

2. **Tell Claude what you want**:
   - "Optimize myserver.example.com"
   - "Benchmark these servers: web1, web2, web3"
   - "Show me optimization results"

That's it! See [CLAUDE_INTERFACE.md](CLAUDE_INTERFACE.md) for examples.

### Alternative: Manual Script Execution

If you prefer running scripts directly:

```bash
# Single server
python3 agents/perf_agent_multi.py --server your-server.example.com --mode balanced

# Multiple servers
python3 agents/perf_agent_multi.py --servers configs/servers.txt --parallel

# View results
python3 scripts/compare_results.py results/*.json
```

See [docs/quick_start.md](docs/quick_start.md) for all commands.

## Features

### Benchmarking Tools
- **CPU**: sysbench (prime calculation, events/sec)
- **Disk I/O**: fio (sequential/random, read/write, IOPS)
- **Memory**: free, vmstat analysis
- **System**: Load average, I/O wait tracking

### Optimization Categories

#### Disk I/O
- `vm.dirty_ratio` - Memory dirty page threshold
- `vm.dirty_background_ratio` - Background writeback threshold
- `vm.vfs_cache_pressure` - VFS cache retention
- I/O scheduler selection (mq-deadline, bfq, kyber)
- Block device readahead
- Queue depth (nr_requests)

#### Memory
- `vm.swappiness` - Swap usage aggressiveness
- Transparent Huge Pages (THP)
- `vm.min_free_kbytes` - Minimum free memory

#### CPU
- CPU governor (performance, powersave, schedutil)
- Scheduler parameters

### Optimization Modes

- **conservative**: Minimal changes, safe for production
- **balanced**: Moderate optimizations, good for most workloads
- **aggressive**: Maximum performance, higher resource usage

## Safety Features

- Automatic backup creation before any changes
- Restore scripts generated for easy rollback
- Dry-run mode for testing
- Explicit change logging

## Usage Examples

### Example 1: Baseline Benchmark Only
```bash
python3 agents/perf_agent_multi.py --server server1.example.com --benchmark-only
```

### Example 2: Optimize with Backups
```bash
python3 agents/perf_agent_multi.py --server server1.example.com --mode balanced --backup
```

### Example 3: Multi-Server Comparison
```bash
python3 agents/perf_agent_multi.py --servers servers.txt --compare-only
```

### Example 4: Restore Original Settings
```bash
ssh server1.example.com 'sudo bash ~/restore_sysctl.sh'
```

## Results Format

Results are saved as JSON files with the following structure:

```json
{
  "server": "server1.example.com",
  "timestamp": "2026-02-19T12:00:00",
  "baseline": {
    "cpu_events_per_sec": 707.5,
    "disk_read_mbps": 112.0,
    "disk_write_mbps": 118.0,
    "score": 44.70
  },
  "optimizations_applied": [...],
  "final_results": {...},
  "improvement_percent": 15.3
}
```

## Contributing

When adding new optimizations:
1. Document the parameter and its effect
2. Add safety checks and validation
3. Include rollback capability
4. Update the optimization guide

## Environment

- Tested on: Fedora 37, RHEL 8/9, CentOS Stream
- Required tools: sysbench, fio, python3
- Privileges: sudo access for applying optimizations

## License

MIT License - See LICENSE file

## Author

Performance Engineering Team
For AIOPS Hackathon 2026
