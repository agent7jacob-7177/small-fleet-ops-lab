# Chapter 7: psycopg 3 helper.
"""fleetdb.py: let psycopg 3 see what is in a libpq service file.

psycopg 3 tries the hosts of a connection string one at a time, with
its own timeout, but only the hosts it can see. With service=NAME the
host list and connect_timeout stay inside ~/.pg_service.conf, and
psycopg makes a single attempt that can hang or fail on the
first host.
inline_service() copies the service's settings into the string."""
import configparser
import os

from psycopg.conninfo import conninfo_to_dict, make_conninfo


def inline_service(conninfo):
    params = conninfo_to_dict(conninfo)
    name = params.pop("service", None)
    if name is None:
        return conninfo
    path = os.environ.get("PGSERVICEFILE",
                          os.path.expanduser("~/.pg_service.conf"))
    services = configparser.ConfigParser(interpolation=None)
    if not services.read(path) or not services.has_section(name):
        raise LookupError(f"no service {name!r} in {path}")
    merged = dict(services[name])
    merged.update(params)
    return make_conninfo("", **merged)
