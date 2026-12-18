#!/bin/zsh
set -u
cd -- "${0:A:h}" || exit 1
export PYTHONDONTWRITEBYTECODE=1
/usr/bin/python3 -B ./kapka.py --live
outcome=$?
printf '\nEnter zavře průvodce. '
read -r ignored
exit "$outcome"
