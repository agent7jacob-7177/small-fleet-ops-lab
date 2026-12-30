# Chapter 7 — Clients

`pg_service.conf` goes in `~/.pg_service.conf` and `pgpass` in `~/.pgpass`, both mode 600, on node3. `fleetdb.py` is the chapter's psycopg 3 helper. Use your own password.

`ch07.sql` creates the `whereami` view and the `probe` table: run it once on the leader, in `appdb`, as `app`. `whereami.py` goes next to `fleetdb.py` and says which server answered and after how long. Both are in the video "psql survived the failover. Our Python apps didn't.":

```bash
python3 whereami.py service=appdb
python3 whereami.py service=appdb --inline
```
