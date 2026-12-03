#!/usr/bin/env bash
# conformIT CLI.
#
# Usage:
#   scripts/conform.sh audit <path>          audit a local checkout (tracked files only: `git add` a
#                                             new file first, or the audit will not see it)
#   scripts/conform.sh audit <target>        clone and audit; <target> is owner/repo, host/owner/repo,
#                                             a clone URL, or a path (see conformit_clone below)
#   scripts/conform.sh audit --all [--detail-dir <dir>] [--targets-file <path>]
#                                             audit every repo in a targets file
#   scripts/conform.sh init                  not implemented yet, see docs/STATE.md
#
# `--detail-dir <dir>`: write each target's full per-finding detail
# (including samples: file:line, not the leaked value itself) to
# <dir>/<owner>-<repo>.md instead of stdout. Without it, stdout carries
# both the detail and the summary table, fine for a human running this
# locally. With it, stdout carries only the summary table (counts, no
# samples), meant for a destination with wider visibility than the
# detail should have. See docs/decisions.md #16.
#
# `--targets-file <path>`: read the target list from <path> instead of
# this repo's own registry/targets.yaml. What makes `audit --all`
# reusable from another org's own workflow instead of only auditing
# conformIT's own declared registry. See docs/decisions.md #17.
#
# `audit` reports. It never rewrites the target and never writes anything
# back to conformIT itself. See docs/decisions.md #2 (no --fix, ever),
# #12 (why this exists and what it doesn't cover), and #13 (why a likely
# secret is the one finding that makes this command exit non-zero: every
# other finding is report-only).
#
# Exit codes: 0 = ran clean, no critical findings. 1 = usage error or a
# target couldn't be reached at all. 2 = ran clean but at least one
# target has a likely secret or a known-malware match; see the CRITICAL banner.
#
# Portable to bash 3.2 (macOS system bash).
set -uo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"

# shellcheck source=lib/audit-checks.sh
. "$HERE/lib/audit-checks.sh"

usage() {
  sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'
}

# Turn a target spec into a clone. Four forms, because the targets are not
# all public GitHub repos:
#
#   owner/repo                       GitHub over https (the default)
#   host.example/owner/repo          another host over https; first segment has a dot
#   ssh://git@host/x/y, git@host:x/y a full clone URL, used exactly as written
#   /abs/path, ./rel, ~/path         a local checkout, cloned so that, like the
#                                    others, only committed content is audited
#
# The last two are how private or internal repos are audited without this
# public repo ever naming them: they go in a gitignored
# registry/targets.local.yaml, run locally with your own credentials. See
# docs/decisions.md #23.
conformit_clone() {
  local spec="$1" dest="$2"
  case "$spec" in
    *://*|*@*:*)
      git clone --quiet --depth 50 "$spec" "$dest" 2>/dev/null ;;
    /*|./*|../*|\~/*)
      git clone --quiet --no-hardlinks "${spec/#\~/$HOME}" "$dest" 2>/dev/null ;;
    */*/*)
      case "${spec%%/*}" in
        *.*) git clone --quiet --depth 50 "https://${spec}.git" "$dest" 2>/dev/null ;;
        *) return 2 ;;
      esac ;;
    */*)
      git clone --quiet --depth 50 "https://github.com/${spec}.git" "$dest" 2>/dev/null ;;
    *) return 2 ;;
  esac
}

# A filename-safe name for a spec: owner/repo -> owner-repo, as before.
conformit_slug() { printf '%s' "$1" | tr -c 'A-Za-z0-9._-' '-'; }

# Printed at the top of every report. Findings are prompts to look closer, and
# a licence or security finding in particular is not an opinion from a lawyer or
# a security professional. Decision #44.
conformit_notice() {
  echo "> conformIT is provided as is, with no warranty or guarantee of any kind,"
  echo "> including of stability or against loss of data. It is not a legal"
  echo "> authority or a cybersecurity expert. Its checks are automated and"
  echo "> heuristic: a finding is a prompt to look, not legal or security advice,"
  echo "> and a report with no findings is not a guarantee."
  echo
}

cmd_audit_all() {
  local detail_dir=""
  local targets_file="$ROOT/registry/targets.yaml"
  while [ $# -gt 0 ]; do
    case "$1" in
      --detail-dir)
        [ -z "${2:-}" ] && { echo "conform.sh: --detail-dir needs a path" >&2; exit 1; }
        detail_dir="$2"
        shift 2
        ;;
      --targets-file)
        [ -z "${2:-}" ] && { echo "conform.sh: --targets-file needs a path" >&2; exit 1; }
        targets_file="$2"
        shift 2
        ;;
      *)
        echo "conform.sh: unrecognised argument to audit --all: $1" >&2
        exit 1
        ;;
    esac
  done

  local workdir rows_file
  workdir="$(mktemp -d)"
  rows_file="$workdir/rows.md"
  : > "$rows_file"
  if [ -n "$detail_dir" ]; then
    mkdir -p "$detail_dir"
  fi
  # Deliberately double-quoted so $workdir expands now, capturing the
  # actual path as a literal string in the trap command. Single-quoting
  # it (shellcheck's usual advice, SC2064) defers the lookup until the
  # signal fires, and since $workdir is `local` to this function, it's
  # out of scope by then, an unbound-variable error under `set -u`. Found
  # by running this script, not by inspection.
  # shellcheck disable=SC2064
  trap "rm -rf '$workdir'" EXIT

  # A deliberately trivial subset of YAML: a flat bulleted list under
  # `targets:`. Grep/sed can parse this; a change to the file's shape
  # means updating this parser too. See registry/targets.yaml's own
  # header and docs/decisions.md #12.
  local targets
  targets="$(grep -E '^[[:space:]]*-[[:space:]]+' "$targets_file" \
    | sed -E 's/^[[:space:]]*-[[:space:]]+//' \
    | sed -E 's/[[:space:]]*#.*$//' \
    | sed '/^$/d')"

  if [ -z "$targets" ]; then
    echo "conform.sh: no targets found in $targets_file" >&2
    exit 1
  fi

  echo "# conformIT audit"
  echo
  echo "Run: $(date -u +%Y-%m-%dT%H:%MZ)"
  echo
  conformit_notice
  echo "Read-only. Repos declared in \`$targets_file\`,"
  echo "cloned fresh for this run. Nothing is written back to any target."
  if [ -n "$detail_dir" ]; then
    echo
    echo "Per-finding detail (file:line samples) is written to"
    echo "\`$detail_dir\`, not shown here. This summary carries counts only."
  fi
  echo

  local crit_total_file="$workdir/crit_total"
  echo 0 > "$crit_total_file"

  local entry repo source clone_dir slug detail_target
  while IFS= read -r entry; do
    [ -z "$entry" ] && continue
    # `owner/name=<path or URL>` reports under owner/name and clones the rest.
    repo="$entry"
    source="$entry"
    if printf '%s' "$entry" | grep -Eq '^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+=.'; then
      repo="${entry%%=*}"
      source="${entry#*=}"
    fi
    clone_dir="$workdir/$(conformit_slug "$repo")"
    if ! conformit_clone "$source" "$clone_dir"; then
      echo "| $repo | ❌ | n/a | n/a | clone failed | n/a |" >> "$rows_file"
      if [ -n "$detail_dir" ]; then
        slug="$(conformit_slug "$repo")"
        {
          echo "### $repo"
          echo
          echo "- ❌ could not clone: missing, renamed, or no access from here"
        } > "$detail_dir/$slug.md"
      else
        echo "### $repo"
        echo
        echo "- ❌ could not clone: missing, renamed, or no access from here"
        echo
      fi
      continue
    fi
    if [ -n "$detail_dir" ]; then
      slug="$(conformit_slug "$repo")"
      detail_target="$detail_dir/$slug.md"
      conformit_audit_repo "$clone_dir" "$repo" "$rows_file" > "$detail_target"
    else
      conformit_audit_repo "$clone_dir" "$repo" "$rows_file"
    fi
    if [ "$CONFORMIT_CRIT" -gt 0 ]; then
      echo "$(($(cat "$crit_total_file") + CONFORMIT_CRIT))" > "$crit_total_file"
    fi
  done <<CONFORMIT_TARGETS
$targets
CONFORMIT_TARGETS

  local crit_total
  crit_total="$(cat "$crit_total_file")"
  if [ "$crit_total" -gt 0 ]; then
    echo "## 🚨 CRITICAL: $crit_total critical finding(s) (possible secrets or malicious packages) across the targets below"
    echo
    echo "Act now. Rotate any genuine credential, and any a malicious package"
    echo "could have read, and notify every collaborator or org member with"
    echo "access. See the flagged repo's own section for specifics."
    echo
  fi

  echo "| Repo | Status | Pass | Warn | Fail | Crit |"
  echo "|---|---|---|---|---|---|"
  cat "$rows_file"

  [ "$crit_total" -gt 0 ] && return 2
  return 0
}

cmd_audit_one() {
  local arg="$1"
  local workdir rows_file repo_path label
  workdir="$(mktemp -d)"
  rows_file="$workdir/rows.md"
  : > "$rows_file"
  # See the matching trap in cmd_audit_all for why this is double-quoted
  # on purpose (SC2064 suppressed deliberately, not overlooked).
  # shellcheck disable=SC2064
  trap "rm -rf '$workdir'" EXIT

  if [ -d "$arg" ]; then
    repo_path="$(cd "$arg" && pwd)"
    label="$arg"
  else
    case "$arg" in
      */*|*@*:*)
        repo_path="$workdir/clone"
        label="$arg"
        if ! conformit_clone "$arg" "$repo_path"; then
          echo "conform.sh: could not clone '$arg' (missing, renamed, or no access from here)" >&2
          exit 1
        fi
        ;;
      *)
        echo "conform.sh: '$arg' is not a local directory, an owner/repo, or a clone URL" >&2
        exit 1
        ;;
    esac
  fi

  conformit_notice
  conformit_audit_repo "$repo_path" "$label" "$rows_file"

  if [ "$CONFORMIT_CRIT" -gt 0 ]; then
    echo "## 🚨 CRITICAL: a possible secret or a malicious package was found"
    echo
    echo "Act now. Rotate any genuine credential, and any a malicious package"
    echo "could have read, and notify every collaborator or org member with"
    echo "access. See details above."
    echo
  fi

  echo "| Repo | Status | Pass | Warn | Fail | Crit |"
  echo "|---|---|---|---|---|---|"
  cat "$rows_file"

  [ "$CONFORMIT_CRIT" -gt 0 ] && return 2
  return 0
}

case "${1:-}" in
  audit)
    case "${2:-}" in
      --all)
        shift 2
        cmd_audit_all "$@"
        ;;
      "")
        echo "conform.sh: audit needs a path, an owner/repo, or --all" >&2
        exit 1
        ;;
      *) cmd_audit_one "$2" ;;
    esac
    ;;
  init)
    echo "conform.sh: init is not implemented yet. See docs/STATE.md." >&2
    exit 1
    ;;
  *)
    usage
    exit 1
    ;;
esac
