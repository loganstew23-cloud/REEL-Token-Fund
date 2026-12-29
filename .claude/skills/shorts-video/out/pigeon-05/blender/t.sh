#!/bin/bash
# t.sh OUT PLACE:t ... : lead's look tests, 4 at a time
cd "$(dirname "$0")"; o=$1; shift; printf '%s\n' "$@" | xargs -P4 -I{} sh -c 'a={}; PL=${a%%:*} RTHREADS=1 /opt/bpy/bin/python ${S:-sheet.py} -- still ${PC:-40} 10 ${a##*:} 2>&1 | grep -E "Error|error:|line [0-9]" | grep -v CUEW'
