# Setting Up Claude Rules

Claude Rules allow you to define custom workflows and guidelines that Claude will automatically follow during your sessions.

## What Are Claude Rules?

Claude Rules are instructions stored in `.claude/rules` in your home directory. When you work with Claude Code, it automatically reads and follows these rules to ensure consistent behavior across sessions.

## Installation

### Option 1: Automatic Setup (Recommended)

```bash
# Create .claude directory if it doesn't exist
mkdir -p ~/.claude

# Copy the rules file
cp claude-rules.md ~/.claude/rules

# Verify installation
cat ~/.claude/rules
```

### Option 2: Manual Setup

1. Create the `.claude` directory:
   ```bash
   mkdir -p ~/.claude
   ```

2. Copy the contents of `claude-rules.md` to `~/.claude/rules`:
   ```bash
   cp claude-rules.md ~/.claude/rules
   ```

3. Verify the installation:
   ```bash
   ls -la ~/.claude/
   cat ~/.claude/rules
   ```

## What This Rules File Does

This performance optimization rules file tells Claude to:

1. **Always Create Backups** before making system changes
2. **Use Standard Tools**: sysbench for CPU, fio for disk I/O
3. **Follow Explicit Documentation**: Show before/after values for all changes
4. **Apply Safety Guidelines**: Never apply changes without user consent
5. **Track Results**: Save all benchmark data in JSON format
6. **Use Bottleneck Thresholds**: Consistent criteria for identifying issues
7. **Follow Optimization Categories**: Disk I/O, Memory, CPU, Network
8. **Generate Reports**: Structured before/after comparisons

## Customization

You can customize the rules to match your environment:

```bash
# Edit the rules file
nano ~/.claude/rules

# Or with your preferred editor
vim ~/.claude/rules
code ~/.claude/rules
```

### Common Customizations

1. **Change Default User**:
   ```
   - SSH access: Use your default username
   ```

2. **Add Your Server Patterns**:
   ```
   - Server naming: *.your-domain.com
   ```

3. **Adjust Thresholds**:
   ```
   - CPU Performance: events/sec < 1000  # Change from 800
   - Disk Read: < 300 MB/s               # Change from 200
   ```

4. **Add Custom Tools**:
   ```
   - Network: iperf3, netperf
   - Monitoring: prometheus, grafana
   ```

## Verifying Rules Are Active

When Claude follows these rules, you'll notice:

- Automatic backup creation before optimizations
- Consistent benchmark methodology (sysbench, fio)
- Structured before/after comparisons
- JSON result files in `~/perf-optimization/results/`
- Safety prompts before applying changes

## Disabling Rules

If you want to temporarily disable the rules:

```bash
# Rename the rules file
mv ~/.claude/rules ~/.claude/rules.disabled

# To re-enable
mv ~/.claude/rules.disabled ~/.claude/rules
```

## Multiple Rule Files

You can have different rule files for different projects:

```bash
# Performance optimization rules
cp performance-rules.md ~/.claude/rules

# Switch to development rules
cp development-rules.md ~/.claude/rules

# Or keep multiple versions
cp performance-rules.md ~/.claude/rules.performance
cp development-rules.md ~/.claude/rules.development

# Activate the one you want
ln -sf ~/.claude/rules.performance ~/.claude/rules
```

## Troubleshooting

### Rules Not Being Followed

1. Check file location:
   ```bash
   ls -la ~/.claude/rules
   ```

2. Check file permissions:
   ```bash
   chmod 644 ~/.claude/rules
   ```

3. Verify content:
   ```bash
   cat ~/.claude/rules | head -20
   ```

### Rules Conflicts

If you have existing Claude rules, you may want to:

1. **Backup existing rules**:
   ```bash
   cp ~/.claude/rules ~/.claude/rules.backup
   ```

2. **Merge with new rules**:
   ```bash
   cat ~/.claude/rules.backup claude-rules.md > ~/.claude/rules.merged
   mv ~/.claude/rules.merged ~/.claude/rules
   ```

## Examples

### Using Rules in a Session

When you work with Claude after setting up these rules:

```bash
# Claude will automatically follow the workflow
claude: "Optimize server performance"

# Claude will:
# 1. Create backups automatically
# 2. Use sysbench and fio for benchmarks
# 3. Show explicit before/after values
# 4. Save results to JSON
# 5. Generate comparison reports
```

### Expected Behavior

**Without Rules**:
```
User: "Optimize disk I/O"
Claude: "Let me tune some parameters..."
[Makes changes without detailed logging]
```

**With Rules**:
```
User: "Optimize disk I/O"
Claude: "Creating backup first..."
        "Current vm.dirty_ratio: 20"
        "Setting vm.dirty_ratio: 10"
        "Reason: Forces more frequent flushes..."
        "Saving results to results/server_20260219.json"
```

## Learn More

- See `GETTING_STARTED.md` for framework setup
- See `docs/optimization_guide.md` for parameter details
- See `docs/quick_start.md` for usage examples

## Contributing

If you improve these rules, please share:
1. Document the change
2. Explain the benefit
3. Test with multiple scenarios
4. Submit a pull request

---

**Note**: Claude Rules are client-side configuration. They don't modify Claude's core behavior, but provide consistent instructions for your workflow.
