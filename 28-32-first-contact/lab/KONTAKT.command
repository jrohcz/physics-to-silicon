#!/bin/zsh
set -u
cd -- "${0:A:h}" || exit 1
export PYTHONDONTWRITEBYTECODE=1
/usr/bin/caffeinate -di /usr/bin/python3 -B ./human.py
outcome=$?
printf '\nEnter zavře průvodce. '
read -r ignored
exit "$outcome"
