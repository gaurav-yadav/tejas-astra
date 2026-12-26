#!/bin/zsh
# Finder may not inherit Homebrew or the default fnm installation from Terminal.
set -eu
cd "${0:A:h}"
export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin:$HOME/.local/share/fnm/aliases/default/bin"
if ! command -v node >/dev/null; then
    print -u2 "Node.js is missing from this shell. Start the bench from a Node-enabled terminal."
    exit 1
fi
if [[ "${1:-}" == "--check" ]]; then
    exec node check.mjs
fi
exec node serve.mjs --open
