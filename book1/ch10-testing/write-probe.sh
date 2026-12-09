#!/bin/bash
# Run on node3.
# write-probe.sh SECONDS
# Once a second, connect to whichever of node1 and node2 accepts writes
# and insert one row into failover_probe. Print one line per attempt:
# the time, then "ok" and the server's address, or "failed".
# The password comes from the variable PGPASSWORD.
conn="host=node1,node2 dbname=appdb user=app connect_timeout=2"
conn="$conn target_session_attrs=read-write"
sql="INSERT INTO failover_probe DEFAULT VALUES"
sql="$sql RETURNING inet_server_addr()"
end=$((SECONDS + ${1:-60}))
while [ $SECONDS -lt $end ]; do
  at=$(date +%T.%3N)
  if server=$(timeout 5 psql "$conn" --quiet --tuples-only \
      --no-align --command "$sql" 2>/dev/null); then
    echo "$at ok $server"
  else
    echo "$at failed"
  fi
  sleep 1
done
