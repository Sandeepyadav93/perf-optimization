#!/bin/bash
# Setup convenient alias for perf-optimization

PERF_DIR="$HOME/perf-optimization"

# Detect shell
if [ -n "$BASH_VERSION" ]; then
    RC_FILE="$HOME/.bashrc"
elif [ -n "$ZSH_VERSION" ]; then
    RC_FILE="$HOME/.zshrc"
else
    echo "Unsupported shell. Please add alias manually."
    exit 1
fi

# Check if alias already exists
if grep -q "alias perf=" "$RC_FILE" 2>/dev/null; then
    echo "✅ Alias 'perf' already exists in $RC_FILE"
    echo ""
    echo "Current alias:"
    grep "alias perf=" "$RC_FILE"
    exit 0
fi

# Add alias
echo "" >> "$RC_FILE"
echo "# Performance Optimization Framework alias" >> "$RC_FILE"
echo "alias perf='cd $PERF_DIR && echo \"📊 Ready for performance optimization!\"'" >> "$RC_FILE"

echo "✅ Alias added to $RC_FILE"
echo ""
echo "To use immediately:"
echo "  source $RC_FILE"
echo ""
echo "Or open a new terminal and type:"
echo "  perf"
echo ""
echo "This will navigate to $PERF_DIR and you can start talking to Claude!"
