# Quick Start Guide

## Installation

### 1. Install Required Tools on Target Servers

```bash
# Fedora/RHEL
sudo dnf install -y sysbench fio

# Ubuntu/Debian
sudo apt install -y sysbench fio
```

### 2. Clone Repository

```bash
git clone <repo-url> perf-optimization
cd perf-optimization
```

## Basic Usage

### Single Server Optimization

```bash
cd agents
python3 perf_agent_multi.py --server your-server.example.com --mode balanced
```

### Multi-Server Optimization

1. Create server list:
```bash
cat > configs/my_servers.txt << EOF
server1.example.com
server2.example.com
server3.example.com
EOF
```

2. Run optimization:
```bash
python3 agents/perf_agent_multi.py \
    --servers configs/my_servers.txt \
    --mode aggressive \
    --parallel \
    --max-workers 4
```

### Dry Run (No Changes)

```bash
python3 agents/perf_agent_multi.py \
    --server your-server.example.com \
    --mode aggressive \
    --dry-run
```

## Optimization Modes

### Conservative (Production-Safe)
- Minimal risk
- Small performance gains (5-10%)
- Safe for production systems
```bash
--mode conservative
```

### Balanced (Recommended)
- Moderate risk
- Good performance gains (10-20%)
- Recommended for most servers
```bash
--mode balanced
```

### Aggressive (Maximum Performance)
- Higher power consumption
- Maximum performance gains (20-40%)
- Use for benchmarking/testing
```bash
--mode aggressive
```

## Common Scenarios

### Scenario 1: Benchmark Only (No Optimization)

```bash
python3 agents/perf_agent_multi.py \
    --server your-server.example.com \
    --benchmark-only
```

### Scenario 2: Optimize Multiple Servers in Parallel

```bash
python3 agents/perf_agent_multi.py \
    --servers configs/my_servers.txt \
    --parallel \
    --max-workers 8 \
    --mode balanced
```

### Scenario 3: Test Optimization (Dry Run)

```bash
python3 agents/perf_agent_multi.py \
    --server your-server.example.com \
    --mode aggressive \
    --dry-run
```

### Scenario 4: Restore Original Settings

On single server:
```bash
ssh your-server.example.com 'sudo bash ~/restore_aggressive.sh'
```

On multiple servers:
```bash
bash scripts/restore_all_servers.sh configs/my_servers.txt
```

## Viewing Results

Results are saved in JSON format in `results/` directory:

```bash
# List recent results
ls -lt results/

# View specific result
cat results/server1_20260219_120000.json | jq

# Compare multiple results
python3 -c "
import json
import sys
for f in sys.argv[1:]:
    with open(f) as fp:
        d = json.load(fp)
        print(f\"{d['server']}: {d['improvement_percent']:+.1f}%\")
" results/*.json
```

## Troubleshooting

### Issue: "sudo: a password is required"

**Solution**: Configure passwordless sudo for performance commands:

```bash
sudo visudo -f /etc/sudoers.d/perf_optimization
```

Add:
```
sandyada ALL=(ALL) NOPASSWD: /usr/sbin/sysctl
sandyada ALL=(ALL) NOPASSWD: /usr/sbin/blockdev
```

### Issue: "sysbench: command not found"

**Solution**: Install benchmarking tools:
```bash
sudo dnf install -y sysbench fio  # Fedora/RHEL
sudo apt install -y sysbench fio  # Ubuntu/Debian
```

### Issue: Low disk performance in benchmarks

**Check**:
1. I/O scheduler: `cat /sys/block/sda/queue/scheduler`
2. Disk type: Is it HDD or SSD?
3. RAID configuration
4. Mount options (noatime, etc.)

### Issue: No improvement after optimization

**Possible reasons**:
1. Server already well-tuned
2. Hardware bottleneck (old CPU, slow disk)
3. Wrong optimization mode for workload
4. Try more aggressive mode

## Best Practices

1. **Always test in dry-run mode first**
   ```bash
   --dry-run
   ```

2. **Start with conservative or balanced mode**
   - Don't jump straight to aggressive

3. **Benchmark during similar workload conditions**
   - Same time of day
   - Similar system load

4. **Keep backups**
   - Backups are automatically created
   - Keep restore scripts handy

5. **Monitor after optimization**
   - Watch for unexpected behavior
   - Check logs for errors

6. **Document your changes**
   - Results are automatically saved
   - Add notes about your environment

## Advanced Usage

### Custom Optimization Parameters

Edit `perf_agent_multi.py` and modify the `mode_values` dictionary:

```python
mode_values = {
    'custom': {
        'vm.dirty_ratio': '8',
        'vm.dirty_background_ratio': '4',
        'vm.swappiness': '5',
        'vm.vfs_cache_pressure': '30',
        'readahead': '8192',
    }
}
```

### Integration with Monitoring

Export results to Prometheus:
```bash
# TODO: Add Prometheus exporter
```

### Automated Scheduling

Add to crontab for regular optimization:
```bash
# Run weekly optimization (dry-run for safety)
0 2 * * 0 cd /home/sandyada/perf-optimization/agents && python3 perf_agent_multi.py --servers ../configs/servers.txt --mode balanced --dry-run
```

## Next Steps

- Read the [Optimization Guide](optimization_guide.md) for detailed parameter explanations
- Review [README.md](../README.md) for architecture details
- Check [Claude Rules](../../.claude/rules) for workflow guidelines
