#!/usr/bin/env bash
# One-time setup for the audit's report encryption (decision #48).
#
#   scripts/setup-report-encryption.sh OWNER/REPO
#
# Makes a fresh keypair, stores the PRIVATE key as the repository secret
# CONFORMIT_REPORT_KEY and the public certificate as the repository variable
# CONFORMIT_REPORT_CERT, and deletes its local copy of the key. The key is never
# printed. Needs `openssl` and an authenticated `gh` that may write secrets and
# variables on that repository. Run it yourself: it changes repository settings.
# Re-running replaces the pair, which is how you rotate it.
set -euo pipefail
repo="${1:?usage: setup-report-encryption.sh OWNER/REPO}"
umask 077
tmp="$(mktemp -d)"
[ -n "$tmp" ] && trap 'rm -rf -- "$tmp"' EXIT
openssl req -x509 -newkey rsa:3072 -nodes -keyout "$tmp/key.pem" -out "$tmp/cert.pem" \
  -subj "/CN=conformit-report" -days 3650 >/dev/null 2>&1
gh secret set CONFORMIT_REPORT_KEY --repo "$repo" < "$tmp/key.pem"
gh variable set CONFORMIT_REPORT_CERT --repo "$repo" < "$tmp/cert.pem"
echo "Set CONFORMIT_REPORT_KEY (secret) and CONFORMIT_REPORT_CERT (variable) on $repo."
echo "The next audit run publishes through the isolated job."
