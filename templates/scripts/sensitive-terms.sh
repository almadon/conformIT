#!/usr/bin/env bash
# conformIT: check text against a private denylist of real values.
# See docs/security-posture.md rule 10.
#
# The denylist (your real domains, hostnames, usernames, project names) must
# not live in a public repository, because the list is itself the disclosure.
# Supply it at run time, from a file outside the repository or from a secret:
#
#   CONFORM_DENYLIST_FILE=/path/outside/the/repo/denylist   one pattern per line
#   CONFORM_DENYLIST='pattern one
#   pattern two'                                          the same, as text
#
# Patterns are extended regular expressions, matched case-insensitively.
# Blank lines and lines starting with # are ignored.
#
#   --staged   the files staged for commit (a pre-commit hook)
#   --tree     every tracked file (CI)
#   --text     standard input (a commit message, a PR title and body)
#
# Prints file:line only, never the matched text, so a hit does not copy the
# value into a log. Exit 0 clean (or no denylist, with a warning), 1 on a hit,
# 2 on a setup error. Portable to bash 3.2.
set -uo pipefail

mode="${1:-}"
case "$mode" in
  --staged | --tree | --text) ;;
  *) echo "usage: sensitive-terms.sh --staged | --tree | --text" >&2; exit 2 ;;
esac

work="$(mktemp -d)" || exit 2
trap 'rm -rf "$work"' EXIT
patterns="$work/patterns"

if [ -n "${CONFORM_DENYLIST_FILE:-}" ]; then
  if [ ! -f "$CONFORM_DENYLIST_FILE" ]; then
    echo "sensitive-terms: CONFORM_DENYLIST_FILE is not a file." >&2
    exit 2
  fi
  # A denylist kept inside the repository would be committed with it.
  top="$(git rev-parse --show-toplevel 2>/dev/null || true)"
  dir="$(cd "$(dirname "$CONFORM_DENYLIST_FILE")" && pwd -P)"
  case "$dir/" in
    "$top"/*)
      if [ -n "$top" ]; then
        echo "sensitive-terms: the denylist is inside this repository. Keep it outside." >&2
        exit 2
      fi
      ;;
  esac
  source_list="$(cat "$CONFORM_DENYLIST_FILE")"
else
  source_list="${CONFORM_DENYLIST:-}"
fi

printf '%s\n' "$source_list" | sed -e 's/[[:space:]]*$//' | grep -v -e '^$' -e '^#' > "$patterns" || true

if [ ! -s "$patterns" ]; then
  echo "sensitive-terms: no denylist configured, so nothing was checked." >&2
  echo "  Set CONFORM_DENYLIST_FILE or CONFORM_DENYLIST. See docs/security-posture.md rule 10." >&2
  exit 0
fi

# Check the patterns once, here, because scan() runs inside a pipeline where
# an exit would not stop the script.
grep -E -f "$patterns" /dev/null 2>/dev/null
if [ $? -eq 2 ]; then
  echo "sensitive-terms: a denylist pattern is not a valid regular expression." >&2
  exit 2
fi

# scan LABEL FILE: print LABEL:LINE for each matching line.
scan() {
  local label="$1" file="$2" out
  out="$(grep -I -n -i -E -f "$patterns" -- "$file" 2>/dev/null)" || return 0
  printf '%s\n' "$out" | cut -d: -f1 | while IFS= read -r n; do
    printf '%s:%s\n' "$label" "$n"
  done
}

report="$work/report"
: > "$report"
case "$mode" in
  --text)
    cat > "$work/stdin"
    scan "text" "$work/stdin" >> "$report"
    ;;
  --staged | --tree)
    if [ "$mode" = "--staged" ]; then
      files="$(git diff --cached --name-only --diff-filter=ACM)"
    else
      files="$(git ls-files)"
    fi
    printf '%s\n' "$files" | while IFS= read -r f; do
      [ -n "$f" ] || continue
      if [ "$mode" = "--staged" ]; then
        # Check what is staged, not the working copy.
        git show ":$f" > "$work/staged" 2>/dev/null || continue
        scan "$f" "$work/staged" >> "$report"
      else
        [ -f "$f" ] || continue
        scan "$f" "$f" >> "$report"
      fi
    done
    ;;
esac

hits="$(grep -c . "$report" || true)"
if [ "${hits:-0}" -gt 0 ]; then
  {
    echo
    echo "sensitive-terms: $hits line(s) match your private denylist."
    echo
    sed 's/^/  /' "$report"
    echo
    echo "  Replace the real value with a reserved placeholder (example.com, 192.0.2.1, alice)."
    echo "  If it was already pushed to a public place, see docs/security-posture.md rule 10."
    echo
  } >&2
  exit 1
fi
exit 0
