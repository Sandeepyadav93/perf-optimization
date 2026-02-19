# 👋 Start Here!

## What Is This?

An **autonomous performance optimization system** where you control everything through **natural language** via Claude.

## How It Works

**You say to Claude:**
> "Optimize myserver.example.com"

**Claude automatically:**
- ✅ Runs benchmarks
- ✅ Identifies bottlenecks
- ✅ Applies optimizations
- ✅ Measures improvements
- ✅ Saves results
- ✅ Creates backups

**You don't run any commands manually!**

---

## Quick Setup (2 Minutes)

### 1. Install Claude Rules (One-Time Setup)

```bash
mkdir -p ~/.claude
cp claude-rules.md ~/.claude/rules
```

This teaches Claude to automatically handle optimization requests.

### 2. Install Tools on Your Servers

```bash
# On each server you want to optimize
sudo dnf install -y sysbench fio  # Fedora/RHEL
sudo apt install -y sysbench fio  # Ubuntu/Debian
```

### 3. Start Using It!

**From any terminal (new or existing):**

```
"Optimize web-server.example.com"
"Benchmark db-server.example.com"
"Test optimization on staging.example.com"
"Compare results from all servers"
```

**Note:** Claude rules persist across sessions - install once, use forever!

See [NEW_SESSION_GUIDE.md](NEW_SESSION_GUIDE.md) for details on using this in new terminals.

---

## Example Interaction

**You:**
> Optimize app-server-01.example.com

**Claude:**
> Running optimization on app-server-01.example.com...
>
> Baseline: Score 43.8
>
> Applying optimizations:
> ✅ vm.dirty_ratio: 20 → 10
> ✅ vm.swappiness: 60 → 10
> ✅ I/O Scheduler: bfq → mq-deadline
>
> Final: Score 51.2 (+16.9% improvement)
>
> Results saved. Backup available for rollback.

**You:**
> Great! Now optimize web-01 and web-02 in parallel

**Claude:**
> Optimizing both servers in parallel...
>
> [Shows results for both]
>
> web-01: +18.5% improvement
> web-02: +17.9% improvement

---

## Key Features

✅ **Natural Language Control** - Just talk to Claude
✅ **Automatic Execution** - No manual commands needed
✅ **Multi-Server Support** - Handle entire fleets
✅ **Safety First** - Automatic backups, dry-run mode
✅ **Result Tracking** - All data saved in JSON
✅ **Easy Rollback** - One command to restore

---

## Documentation

- **New here?** Read [GETTING_STARTED.md](GETTING_STARTED.md)
- **Want examples?** See [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md)
- **Claude interface?** Check [CLAUDE_INTERFACE.md](CLAUDE_INTERFACE.md)
- **Setup Claude rules?** Read [CLAUDE_RULES_SETUP.md](CLAUDE_RULES_SETUP.md)
- **Parameter details?** See [docs/optimization_guide.md](docs/optimization_guide.md)
- **Hackathon demo?** Look at [HACKATHON_GUIDE.md](HACKATHON_GUIDE.md)

---

## Common Commands (Through Claude)

**Optimization:**
- "Optimize server.example.com"
- "Aggressively optimize test-server.example.com"
- "Conservative optimization on prod-server.example.com"

**Testing:**
- "Test optimization on server.example.com" (dry-run)
- "Benchmark server.example.com" (no changes)

**Multiple Servers:**
- "Optimize these servers: web1, web2, web3"
- "Optimize all servers in configs/servers.txt"

**Results:**
- "Show me the optimization results"
- "Compare performance across all servers"
- "Which server improved the most?"

**Rollback:**
- "Restore server.example.com to original settings"

---

## Need Help?

1. **First time?** Start with [GETTING_STARTED.md](GETTING_STARTED.md)
2. **Want examples?** Check [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md)
3. **Using Claude?** Read [CLAUDE_INTERFACE.md](CLAUDE_INTERFACE.md)

---

## Quick Test

After setting up Claude rules, try this:

**Say to Claude:**
> "Benchmark my-test-server.example.com without making any changes"

Claude should automatically run the benchmark and show you results!

---

**Next Step:** Read [GETTING_STARTED.md](GETTING_STARTED.md) for complete setup.
