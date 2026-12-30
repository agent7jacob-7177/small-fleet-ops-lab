#!/usr/bin/env python3
"""whereami.py CONNINFO [--inline]

Connect with psycopg 3, then say which server answered and how long the
connection took, or why it failed. --inline expands a service first
(see fleetdb.py)."""
import sys
import time

import psycopg

from fleetdb import inline_service

conninfo = sys.argv[1]
if "--inline" in sys.argv[2:]:
    conninfo = inline_service(conninfo)
start = time.monotonic()
try:
    with psycopg.connect(conninfo) as conn:
        server, role = conn.execute("TABLE whereami").fetchone()
except psycopg.OperationalError as exc:
    why = str(exc).splitlines()[0]
    sys.exit(f"failed after {time.monotonic() - start:.1f} s: {why}")
print(f"connected to {server} ({role}) after "
      f"{time.monotonic() - start:.1f} s")
