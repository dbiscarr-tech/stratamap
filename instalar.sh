#!/usr/bin/env bash
# Shim kept until 2.0: runs install.sh with the same arguments, exit code and stdin.
exec bash "$(dirname "${BASH_SOURCE[0]}")/install.sh" "$@"
