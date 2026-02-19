# Linux Performance Optimization Guide

## Table of Contents
1. [Disk I/O Optimizations](#disk-io-optimizations)
2. [Memory Optimizations](#memory-optimizations)
3. [CPU Optimizations](#cpu-optimizations)
4. [Network Optimizations](#network-optimizations)
5. [Benchmarking Best Practices](#benchmarking-best-practices)

## Disk I/O Optimizations

### vm.dirty_ratio
**Default**: 20
**Recommended**: 10 (balanced), 5 (aggressive)
**Effect**: Percentage of system memory that can be dirty before processes are forced to write

```bash
sudo sysctl -w vm.dirty_ratio=10
```

**When to use**:
- ✅ High disk write workloads
- ✅ Need consistent I/O latency
- ❌ Systems with limited RAM

**Impact**: Forces more frequent flushes, reducing burst I/O but improving responsiveness

---

### vm.dirty_background_ratio
**Default**: 10
**Recommended**: 5 (balanced), 3 (aggressive)
**Effect**: Percentage of memory that triggers background writeback

```bash
sudo sysctl -w vm.dirty_background_ratio=5
```

**When to use**:
- ✅ Avoid I/O spikes
- ✅ Smooth write patterns needed
- ❌ Write-heavy workloads with small RAM

---

### vm.vfs_cache_pressure
**Default**: 100
**Recommended**: 50 (balanced), 25 (aggressive)
**Effect**: Controls tendency to reclaim directory and inode cache

```bash
sudo sysctl -w vm.vfs_cache_pressure=50
```

**When to use**:
- ✅ Metadata-heavy workloads (many files)
- ✅ Database servers
- ❌ Memory-constrained systems

---

### I/O Scheduler
**Default**: Varies (often bfq or mq-deadline)
**Recommended**:
- **mq-deadline**: Server/database workloads (best throughput)
- **bfq**: Desktop/interactive (best latency)
- **kyber**: SSD optimized
- **none**: NVMe with hardware scheduling

```bash
echo mq-deadline | sudo tee /sys/block/sda/queue/scheduler
```

**Comparison**:
| Scheduler   | Best For          | Throughput | Latency | Fairness |
|-------------|-------------------|------------|---------|----------|
| mq-deadline | Servers, DB       | ⭐⭐⭐       | ⭐⭐     | ⭐⭐      |
| bfq         | Desktop, Interactive | ⭐⭐     | ⭐⭐⭐    | ⭐⭐⭐     |
| kyber       | Fast SSDs         | ⭐⭐⭐       | ⭐⭐⭐    | ⭐⭐      |
| none        | NVMe              | ⭐⭐⭐       | ⭐⭐⭐    | ⭐       |

---

### Block Device Readahead
**Default**: 256 KB
**Recommended**: 1024-4096 KB for sequential workloads
**Effect**: Amount of data prefetched during sequential reads

```bash
sudo blockdev --setra 4096 /dev/sda
```

**When to use**:
- ✅ Sequential read workloads (streaming, backups)
- ✅ Large file operations
- ❌ Random I/O patterns
- ❌ Small file workloads

---

### Queue Depth (nr_requests)
**Default**: 64-128
**Recommended**: 256 (balanced), 1024+ (aggressive)
**Effect**: Number of I/O requests that can be queued

```bash
echo 1024 | sudo tee /sys/block/sda/queue/nr_requests
```

**When to use**:
- ✅ High concurrency workloads
- ✅ SSD/NVMe storage
- ❌ Single-threaded applications
- ❌ Rotating disks (HDD)

---

## Memory Optimizations

### vm.swappiness
**Default**: 60
**Recommended**: 10 (balanced), 1 (aggressive)
**Effect**: Tendency to swap memory to disk

```bash
sudo sysctl -w vm.swappiness=10
```

**When to use**:
- ✅ Systems with plenty of RAM
- ✅ Latency-sensitive applications
- ❌ Memory-constrained systems
- ❌ Swap needed for hibernate

**Impact**: Lower values keep more in RAM, higher values swap more aggressively

---

### Transparent Huge Pages (THP)
**Default**: madvise
**Options**: always, madvise, never
**Effect**: Automatic use of 2MB pages instead of 4KB

```bash
echo always | sudo tee /sys/kernel/mm/transparent_hugepage/enabled
```

**When to use**:
- ✅ **always**: Database servers, large memory applications
- ✅ **madvise**: General purpose (applications request THP explicitly)
- ✅ **never**: Latency-sensitive real-time systems

**Tradeoffs**:
- Pros: Reduced TLB misses, better memory performance
- Cons: Potential memory bloat, allocation latency spikes

---

### vm.min_free_kbytes
**Default**: Varies by system RAM
**Recommended**: 256 MB - 1 GB for high-memory systems
**Effect**: Minimum free memory reserved

```bash
sudo sysctl -w vm.min_free_kbytes=262144  # 256 MB
```

**When to use**:
- ✅ High-throughput network I/O
- ✅ Systems with >32GB RAM
- ❌ Low memory systems

---

## CPU Optimizations

### CPU Governor
**Default**: schedutil (balanced)
**Options**: performance, powersave, schedutil, ondemand
**Effect**: CPU frequency scaling policy

```bash
for cpu in /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor; do
    echo performance | sudo tee $cpu
done
```

**Comparison**:
| Governor    | Performance | Power Usage | Latency | Use Case              |
|-------------|-------------|-------------|---------|-----------------------|
| performance | ⭐⭐⭐        | High        | ⭐⭐⭐    | Max performance       |
| schedutil   | ⭐⭐         | Medium      | ⭐⭐     | Balanced (default)    |
| ondemand    | ⭐⭐         | Medium      | ⭐      | Older balanced mode   |
| powersave   | ⭐          | Low         | ⭐      | Battery/power saving  |

---

## Network Optimizations

### TCP Buffer Sizes
**Effect**: Network throughput and memory usage

```bash
sudo sysctl -w net.core.rmem_max=134217728
sudo sysctl -w net.core.wmem_max=134217728
sudo sysctl -w net.ipv4.tcp_rmem="4096 87380 134217728"
sudo sysctl -w net.ipv4.tcp_wmem="4096 65536 134217728"
```

**When to use**:
- ✅ High-bandwidth networks (10Gbps+)
- ✅ Long-distance connections (high latency)

---

### TCP Congestion Control
**Default**: cubic
**Options**: cubic, bbr, reno
**Effect**: How TCP handles network congestion

```bash
sudo sysctl -w net.ipv4.tcp_congestion_control=bbr
```

**Comparison**:
- **BBR**: Best for high-bandwidth, high-latency (modern networks)
- **cubic**: Default, good general purpose
- **reno**: Legacy, conservative

---

## Benchmarking Best Practices

### CPU Benchmarking

```bash
# Sysbench CPU test
sysbench cpu --cpu-max-prime=20000 --threads=4 --time=10 run

# Monitor during test
watch -n 1 'cat /proc/cpuinfo | grep MHz'
```

**Key Metrics**:
- Events per second
- CPU frequency (ensure performance mode is active)
- Context switches

---

### Disk I/O Benchmarking

```bash
# Sequential read/write
fio --name=seqtest --filename=/path/test --size=1G \
    --rw=readwrite --bs=1M --direct=1 --runtime=30

# Random 4K read/write (IOPS test)
fio --name=randtest --filename=/path/test --size=1G \
    --rw=randrw --bs=4k --direct=1 --runtime=30 \
    --numjobs=4 --ioengine=libaio --iodepth=16
```

**Key Metrics**:
- Sequential: MB/s (throughput)
- Random: IOPS (operations per second)
- Latency percentiles (p50, p95, p99)

---

### Memory Benchmarking

```bash
# Check for memory pressure
vmstat 1 10

# STREAM benchmark (if available)
stream
```

**Key Metrics**:
- Memory bandwidth (GB/s)
- Cache hit rates
- Page faults

---

## Making Changes Permanent

Add to `/etc/sysctl.conf` or `/etc/sysctl.d/99-performance.conf`:

```bash
# Disk I/O
vm.dirty_ratio = 10
vm.dirty_background_ratio = 5
vm.vfs_cache_pressure = 50

# Memory
vm.swappiness = 10
vm.min_free_kbytes = 262144

# Apply changes
sudo sysctl -p
```

For systemd settings, create `/etc/systemd/system/performance-tuning.service`

---

## Quick Reference

### Conservative Profile (Production-Safe)
```bash
sudo sysctl -w vm.dirty_ratio=15
sudo sysctl -w vm.swappiness=30
echo mq-deadline | sudo tee /sys/block/sda/queue/scheduler
```

### Balanced Profile (Recommended)
```bash
sudo sysctl -w vm.dirty_ratio=10
sudo sysctl -w vm.dirty_background_ratio=5
sudo sysctl -w vm.swappiness=10
echo mq-deadline | sudo tee /sys/block/sda/queue/scheduler
sudo blockdev --setra 2048 /dev/sda
```

### Aggressive Profile (Maximum Performance)
```bash
sudo sysctl -w vm.dirty_ratio=5
sudo sysctl -w vm.dirty_background_ratio=3
sudo sysctl -w vm.swappiness=1
sudo sysctl -w vm.vfs_cache_pressure=25
echo mq-deadline | sudo tee /sys/block/sda/queue/scheduler
sudo blockdev --setra 4096 /dev/sda
echo 1024 | sudo tee /sys/block/sda/queue/nr_requests
echo performance | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
echo always | sudo tee /sys/kernel/mm/transparent_hugepage/enabled
```

---

## Troubleshooting

### High I/O Wait
1. Check I/O scheduler: `cat /sys/block/sda/queue/scheduler`
2. Monitor disk stats: `iostat -x 1`
3. Reduce dirty ratios
4. Increase queue depth

### Memory Pressure
1. Check swap usage: `free -h`
2. Reduce swappiness
3. Enable THP
4. Check for memory leaks

### CPU Bottleneck
1. Check governor: `cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor`
2. Set to performance mode
3. Check process affinity
4. Monitor context switches: `vmstat 1`

---

**Last Updated**: 2026-02-19
**Maintained By**: Performance Engineering Team
