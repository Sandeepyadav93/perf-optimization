# Quick Reference Card

## First Time Setup (One-Time)

```bash
# 1. Install Claude Rules
mkdir -p ~/.claude
cp claude-rules.md ~/.claude/rules

# 2. Optional: Setup alias
bash scripts/setup_alias.sh
source ~/.bashrc
```

Done! Now works in all future Claude sessions.

---

## Every New Terminal Session

### Option A: Just Ask (Easiest)
```
Open any terminal → Talk to Claude
```

### Option B: Navigate First (Recommended)
```bash
cd ~/perf-optimization  # or just: perf (if you setup alias)
# Now talk to Claude
```

---

## Common Commands (Say to Claude)

### Single Server
```
"Optimize server.example.com"
"Benchmark server.example.com"
"Test optimization on server.example.com"
```

### Multiple Servers
```
"Optimize web1, web2, web3"
"Optimize all servers in configs/servers.txt"
```

### Modes
```
"Conservative optimization on prod-server.example.com"
"Aggressive optimization on test-server.example.com"
```

### Results
```
"Show me the results"
"Compare all optimizations"
"Which server improved most?"
```

### Rollback
```
"Restore server.example.com"
```

---

## File Locations

```
~/perf-optimization/
├── agents/perf_agent_multi.py   # Main agent
├── results/                      # All results (JSON)
├── configs/                      # Server lists
└── scripts/                      # Utilities
```

---

## Optimization Modes

| Mode | Risk | Improvement | Use Case |
|------|------|-------------|----------|
| Conservative | Low | 5-10% | Production |
| Balanced (default) | Medium | 10-20% | Most servers |
| Aggressive | Higher | 20-40% | Testing/Benchmarking |

---

## Common Patterns

```
# Pattern 1: Standard optimization
You: "Optimize myserver.com"
Claude: [runs balanced mode, shows results]

# Pattern 2: Test first
You: "Test optimization on myserver.com"
Claude: [shows what WOULD change]
You: "Apply it"
Claude: [applies changes]

# Pattern 3: Multiple servers
You: "Optimize server1, server2, server3"
Claude: [processes in parallel, shows comparison]

# Pattern 4: Compare results
You: "Show results from last week"
Claude: [displays all recent optimizations]
```

---

## Troubleshooting

**Problem:** Claude doesn't auto-run optimization

**Solution:** Check Claude rules installed:
```bash
cat ~/.claude/rules | head -20
```

**Problem:** Can't find directory

**Solution:** Either:
- `cd ~/perf-optimization` first
- Tell Claude: "perf-optimization is at ~/perf-optimization"

---

## Remember

✅ Claude rules = One-time install, works forever
✅ Each new session = Just start talking to Claude
✅ No manual commands needed
✅ Results automatically saved

---

## Quick Test

Open a new terminal and say:
> "Benchmark test-server.example.com"

If Claude runs it automatically = ✅ Working!

---

## Help

- New sessions: [NEW_SESSION_GUIDE.md](NEW_SESSION_GUIDE.md)
- Examples: [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md)
- Full guide: [CLAUDE_INTERFACE.md](CLAUDE_INTERFACE.md)
