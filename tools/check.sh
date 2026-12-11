#!/bin/bash
# The checks a builder names, one result line each (tools/check.py says how; docs/testing_catalog.md, "Checking a change").
#   tools/check.sh load flight          tools/check.sh list          tools/check.sh selftest
exec python3 "$(dirname "$0")/check.py" "$@"
