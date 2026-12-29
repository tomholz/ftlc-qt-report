#!/bin/bash
# the compiler with at most 3 GB of address space, so that a compiler that does not stop cannot use up the memory
ulimit -v 3000000
exec <qt>/scratch/report/v055/fix119v/k3/everything/build/ftlc "$@"
