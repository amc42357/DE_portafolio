#!/usr/bin/env bash
# Create github.com/amc42357/DE_portafolio via the GitHub API using a PAT for amc42357.
# Do not use a token from another GitHub user (e.g. administradorgeneral); the script checks the token owner.
#
# Prerequisites: classic PAT with "repo", or fine-grained with repository creation for amc42357.
#
# Usage:
#   export GITHUB_TOKEN=ghp_xxxxxxxx   # PAT owned by amc42357
#   ./scripts/create_github_repo_amc42357.sh
#
# Then push (SSH host must match ~/.ssh/config for github-amc42357):
#   git push -u origin main

set -euo pipefail

TOKEN="${GITHUB_TOKEN:-${GH_TOKEN:-}}"
if [[ -z "${TOKEN}" ]]; then
  echo "Set GITHUB_TOKEN or GH_TOKEN to a Personal Access Token for account amc42357." >&2
  exit 1
fi

USER_JSON="$(curl -sS -H "Authorization: Bearer ${TOKEN}" -H "Accept: application/vnd.github+json" https://api.github.com/user)"
LOGIN="$(printf '%s' "${USER_JSON}" | python3 -c "import json,sys; print(json.load(sys.stdin).get('login',''))")"

if [[ "${LOGIN}" != "amc42357" ]]; then
  echo "Refusing: this token is for GitHub user '${LOGIN}', not amc42357. Use a PAT from the amc42357 account only." >&2
  exit 1
fi

RESP="$(curl -sS -w "\n%{http_code}" -X POST \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Accept: application/vnd.github+json" \
  https://api.github.com/user/repos \
  -d '{"name":"DE_portafolio","description":"Data Engineering portfolio monorepo","private":false,"auto_init":false}')"

BODY="$(echo "${RESP}" | head -n -1)"
CODE="$(echo "${RESP}" | tail -n 1)"

if [[ "${CODE}" == "201" ]]; then
  echo "${BODY}" | python3 -c "import json,sys; d=json.load(sys.stdin); print('Created:', d.get('html_url',''))"
  exit 0
fi

if [[ "${CODE}" == "422" ]]; then
  if printf '%s' "${BODY}" | python3 -c "import json,sys; d=json.load(sys.stdin); s=(d.get('message') or '') + str(d.get('errors')); sys.exit(0 if 'already exists' in s.lower() else 1)" 2>/dev/null; then
    echo "Repository amc42357/DE_portafolio already exists. You can run: git push -u origin main"
    exit 0
  fi
fi

echo "GitHub API error HTTP ${CODE}: ${BODY}" >&2
exit 1
