# Starting a New Claude Session

## Quick Answer

**Option 1: Just Ask (Simplest)**

Start from anywhere and just say:
> "Optimize server.example.com"

Claude will automatically find the perf-optimization directory and run the optimization.

**Option 2: Set Context First (Recommended)**

```bash
cd ~/perf-optimization
```

Then say:
> "Optimize server.example.com"

---

## Detailed Workflow

### First Time Ever

1. **Install Claude Rules** (one-time setup):
   ```bash
   mkdir -p ~/.claude
   cp ~/perf-optimization/claude-rules.md ~/.claude/rules
   ```

2. **That's it!** Claude rules are now active for all future sessions.

### Every New Session

You have two options:

#### Option A: Let Claude Find It (Zero Setup)

Just open a new terminal and say:
> "Optimize my-server.example.com"

Claude will:
- Automatically find `~/perf-optimization/` directory
- Navigate there
- Run the optimization
- Show results

**No setup needed!**

#### Option B: Start in the Right Directory (Cleaner)

```bash
cd ~/perf-optimization
```

Then talk to Claude:
> "Optimize my-server.example.com"

This is slightly cleaner because Claude doesn't need to search for the directory.

---

## Example: Brand New Terminal

### Scenario 1: From Any Directory

```bash
# You open a new terminal
# You're in /home/sandyada (or wherever)
```

**You say to Claude:**
> "Optimize web-server.example.com"

**Claude responds:**
> I'll navigate to the perf-optimization directory and run the optimization...
>
> [Changes to ~/perf-optimization automatically]
> [Runs the optimization]
> [Shows results]

**No manual navigation needed!**

---

### Scenario 2: Navigate First (Recommended)

```bash
# You open a new terminal
cd ~/perf-optimization
```

**You say to Claude:**
> "Optimize web-server.example.com"

**Claude responds:**
> Running optimization on web-server.example.com...
>
> [Immediately runs optimization since we're already in the right directory]
> [Shows results]

---

## What About Different Servers?

Each time you want to optimize a different server, just tell Claude:

```
# Session 1
You: "Optimize server1.example.com"
Claude: [optimizes server1]

# Later in same session, or new session
You: "Optimize server2.example.com"
Claude: [optimizes server2]

# Next day, new terminal
You: "Optimize server3.example.com"
Claude: [optimizes server3]
```

**No configuration change needed between servers!**

---

## What If Claude Can't Find the Directory?

If Claude says it can't find the perf-optimization directory:

**Tell Claude where it is:**
> "The perf-optimization directory is at ~/perf-optimization"

Or just navigate there first:
```bash
cd ~/perf-optimization
```

Then continue normally.

---

## Best Practice for New Sessions

### Quick Start Template

```bash
# Open new terminal
cd ~/perf-optimization

# Now you can run any optimization commands through Claude
# "Optimize server1.example.com"
# "Compare all results"
# "Benchmark server2.example.com"
```

### Or Create an Alias

Add to your `~/.bashrc`:

```bash
alias perf='cd ~/perf-optimization && echo "Ready for performance optimization!"'
```

Then:
```bash
perf  # Instantly ready
```

---

## Common Session Workflows

### Workflow 1: Quick Single Server Optimization

```bash
# New terminal
```

**Say to Claude:**
> "Optimize web1.example.com"

Done! Results shown automatically.

---

### Workflow 2: Multiple Servers in One Session

```bash
# New terminal
cd ~/perf-optimization
```

**Say to Claude:**
> "Optimize web1.example.com"

[Wait for completion]

> "Now optimize web2.example.com"

[Wait for completion]

> "Compare the results"

---

### Workflow 3: Fleet Optimization

```bash
# New terminal
cd ~/perf-optimization
```

**Say to Claude:**
> "Optimize all servers in configs/production_servers.txt"

Claude handles the entire fleet automatically.

---

## Session Context

### What Persists Across Sessions?

✅ **Persists:**
- Claude rules (in `~/.claude/rules`)
- All optimization results (in `results/` directory)
- Server configurations (in `configs/`)
- Backup scripts on remote servers

❌ **Doesn't Persist:**
- Current working directory (you start in home directory each time)
- Claude's memory of previous conversation

### What This Means

Each new session is fresh:
- No need to "reset" anything
- Just start optimizing
- All your data is still there in `results/`

---

## Troubleshooting New Sessions

### Problem: "Claude doesn't automatically run the optimization"

**Solution:** Make sure Claude rules are installed:
```bash
cat ~/.claude/rules | head -20
```

Should show the performance optimization rules.

If not:
```bash
cp ~/perf-optimization/claude-rules.md ~/.claude/rules
```

---

### Problem: "Can't find perf_agent_multi.py"

**Solution:** Either:
1. Navigate to the directory first: `cd ~/perf-optimization`
2. Tell Claude: "The perf-optimization directory is at ~/perf-optimization"

---

### Problem: "Different server not working"

**Solution:** Just specify the full hostname:
```
"Optimize server.example.com"  ✅ Good
"Optimize server"              ❌ May not work
```

---

## Advanced: Multiple Perf-Optimization Installations

If you have the framework installed in different locations:

**Tell Claude which one to use:**
> "Use the perf-optimization at /opt/perf-tools and optimize server1.example.com"

Or navigate there first:
```bash
cd /opt/perf-tools
```

---

## Summary

### Absolute Minimum

```bash
# Open new terminal (anywhere)
```

**Say to Claude:**
> "Optimize my-server.example.com"

That's it! Claude handles everything.

### Recommended

```bash
# Open new terminal
cd ~/perf-optimization
```

**Say to Claude:**
> "Optimize my-server.example.com"

Slightly cleaner, same result.

### Best Practice

```bash
# Add to ~/.bashrc
alias perf='cd ~/perf-optimization'

# Then in new terminal:
perf
```

**Say to Claude:**
> "Optimize my-server.example.com"

---

## Quick Reference

| Scenario | What to Do |
|----------|------------|
| First time ever | `cp ~/perf-optimization/claude-rules.md ~/.claude/rules` |
| New terminal (simple) | Just talk to Claude, it finds the directory |
| New terminal (recommended) | `cd ~/perf-optimization` first |
| Different server | Just say "Optimize different-server.example.com" |
| Can't find directory | Tell Claude: "perf-optimization is at ~/perf-optimization" |

---

**Next:** Try opening a new terminal right now and say: "Benchmark test-server.example.com"
