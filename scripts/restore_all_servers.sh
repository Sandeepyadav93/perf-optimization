#!/bin/bash
# Restore all servers to original settings
# Usage: ./restore_all_servers.sh servers.txt

if [ -z "$1" ]; then
    echo "Usage: $0 <server_list_file>"
    exit 1
fi

SERVER_LIST="$1"

if [ ! -f "$SERVER_LIST" ]; then
    echo "Error: Server list file not found: $SERVER_LIST"
    exit 1
fi

echo "=== Restoring settings on all servers ==="
echo ""

while IFS= read -r server || [ -n "$server" ]; do
    # Skip comments and empty lines
    [[ "$server" =~ ^#.*$ ]] && continue
    [[ -z "$server" ]] && continue

    echo "Restoring: $server"
    ssh sandyada@"$server" 'bash ~/restore_aggressive.sh 2>/dev/null || bash ~/restore_sysctl.sh 2>/dev/null' &
done < "$SERVER_LIST"

wait

echo ""
echo "✅ All servers restored!"
