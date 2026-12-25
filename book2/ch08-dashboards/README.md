# Chapter 8: Dashboards

`check_dashboards.py` goes in `/home/admin/fleet-dashboards` on node3, mode 755. It runs every panel query in your
dashboard files and lists the ones that find nothing.

    ~/fleet-dashboards/check_dashboards.py /var/lib/grafana/dashboards
