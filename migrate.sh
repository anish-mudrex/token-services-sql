#!/bin/bash
# Generate a migration file and prefix it with the next 4-digit index.
# Usage: ./migrate.sh ["add totp tables"]
# Creates: migrations/versions/0001_{alembic_version}_add_totp_tables.py
# Without a message: migrations/versions/0001_{alembic_version}.py
# Only the new file is renamed. Existing files are not changed.

set -euo pipefail
shopt -s nullglob # A glob with no match gives no items, not the pattern itself.

VERSIONS_DIR="migrations/versions"                 # Alembic migration files.
INDEX_WIDTH=4                                      # Digits in the index prefix, e.g. 0001.
INDEX_PATTERN="^([0-9]{$INDEX_WIDTH})_.*\.py$"     # Matches 0001_abc123_message.py.
MESSAGE="${1:-}"                                   # Optional migration message.

# Pass -m to flask only when a message is given.
migrate_args=()
if [ -n "$MESSAGE" ]; then
  migrate_args=(-m "$MESSAGE")
fi

# Find the highest existing index.
last_index=0
for path in "$VERSIONS_DIR"/*.py; do
  file_name="${path##*/}"                          # Remove the directory part.
  if [[ $file_name =~ $INDEX_PATTERN ]]; then
    file_index=$((10#${BASH_REMATCH[1]}))          # 10#: read 0008 as decimal, not octal.
    if ((file_index > last_index)); then
      last_index=$file_index
    fi
  fi
done
next_index=$(printf "%0${INDEX_WIDTH}d" $((last_index + 1))) # e.g. 0002.

files_before=$(ls "$VERSIONS_DIR")                 # File names before flask adds one.
flask db migrate "${migrate_args[@]+"${migrate_args[@]}"}"

# Rename only the files that flask added.
for path in "$VERSIONS_DIR"/*.py; do
  file_name="${path##*/}"                          # e.g. abc123_add_totp_tables.py or abc123_.py.
  if grep -qxF "$file_name" <<< "$files_before"; then
    continue                                       # Existing file: do not rename.
  fi
  base_name="${file_name%.py}"                     # Remove the extension.
  base_name="${base_name%_}"                       # Remove the trailing _ of an empty message.
  new_file_name="${next_index}_${base_name}.py"    # e.g. 0002_abc123_add_totp_tables.py.
  mv "$path" "$VERSIONS_DIR/$new_file_name"
  echo ">> Renamed to $new_file_name"
done
