# Small Fleet Ops Lab

This folder holds the scripts and configuration files that accompany
*PostgreSQL High Availability with Patroni: A Hands-On Guide for Small
Clusters* (Small Fleet Ops Book 1).  You can copy each file to the
machine it belongs to and run the commands in order.

## What you need

- Three machines or VMs running Ubuntu 26.04 LTS (four if you want the
  part-time replica on node4).
- The book's machines had 2 cores, 3 GB of memory and a 20 GB disk each.
- A user called `admin` that can run commands with `sudo`.
- SSH access from your laptop to every machine.

## Folder layout

| Chapter | Folder |
|---|---|
| 2 — Planning | book1/ch02-planning/ |
| 4 — etcd | book1/ch04-etcd/ |
| 5 — Patroni | book1/ch05-patroni/ |
| 6 — Settings | book1/ch06-settings/ |
| 7 — Clients | book1/ch07-clients/ |
| 8 — Day-two | book1/ch08-day-two/ |
| 9 — Failures | book1/ch09-failures/ |
| 10 — Testing | book1/ch10-testing/ |
| 11 — Watching | book1/ch11-watching/ |

Each subfolder has a short README that
says where each file goes.

## Book 2: Self-Hosted Monitoring

| Chapter | Folder |
|---|---|
| 8 — Dashboards | book2/ch08-dashboards/ |

One file so far: the checker from the video "My dashboard showed zero
errors. It was wrong." The book is at
https://www.amazon.com/dp/B0HVW755MP.

## Videos

| Video | Folder |
|---|---|
| Same AI, CPU vs GPU: 8x or 45x? And what's a TPU? | videos/cpu-gpu-tpu/ |
| 12x Faster Than Chrome? I Tested Lightpanda on Real Websites | videos/lightpanda-test/ |
| My AI said "all tests pass". It was wrong 28 times out of 36 | videos/harness-test/ |

## Licence

All scripts and configuration files in this repository are licensed
under the MIT License.  See `LICENSE`.

These scripts accompany the book *PostgreSQL High Availability with Patroni*
(https://www.amazon.com/dp/B0HTX9PVLK).
