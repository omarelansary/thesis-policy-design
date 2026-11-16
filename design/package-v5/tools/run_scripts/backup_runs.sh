#!/bin/bash
# Archive the raw run records (git-excluded, 200+ MB, not recoverable if lost) to a folder the human names. Usage: backup_runs.sh DEST_FOLDER
# Never deletes anything; refuses a destination inside the repository; writes a sha256 manifest next to the archive.
DEST=$1
[ -n "$DEST" ] || { echo "usage: backup_runs.sh DEST_FOLDER (outside the repository)"; exit 2; }
cd /home/omar/Documents/thesis-policy-design || exit 2
case "$(readlink -f "$DEST")" in "$(pwd)"*) echo "refused: the destination is inside the repository"; exit 3;; esac
mkdir -p "$DEST" || exit 2
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
tar -czf "$DEST/runs-$STAMP.tar.gz" design/package-v5/inputs/pilot/local || exit 4
( cd "$DEST" && sha256sum "runs-$STAMP.tar.gz" > "runs-$STAMP.sha256" )
tar -tzf "$DEST/runs-$STAMP.tar.gz" | wc -l | xargs echo "files archived:"
cat "$DEST/runs-$STAMP.sha256"
