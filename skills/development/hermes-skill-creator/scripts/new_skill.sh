#!/bin/sh
# Scaffold a Hermes skill directory from the bundled template.
#
# Usage: new_skill.sh <category> <skill-slug> [skills-root]
#   skills-root defaults to ~/.hermes/skills
set -eu

if [ "$#" -lt 2 ]; then
    echo "usage: new_skill.sh <category> <skill-slug> [skills-root]" >&2
    exit 2
fi

CATEGORY="$1"
SLUG="$2"
ROOT="${3:-$HOME/.hermes/skills}"
TEMPLATE="$(dirname "$0")/../templates/SKILL.md.tmpl"

case "$SLUG" in
    [a-z]*) ;;
    *) echo "error: slug must match ^[a-z][a-z0-9_-]*$" >&2; exit 1 ;;
esac
if printf '%s' "$SLUG" | grep -qv '^[a-z][a-z0-9_-]*$'; then
    echo "error: slug must match ^[a-z][a-z0-9_-]*$" >&2
    exit 1
fi
if [ ! -f "$TEMPLATE" ]; then
    echo "error: template not found at $TEMPLATE" >&2
    exit 1
fi

DEST="$ROOT/$CATEGORY/$SLUG"
if [ -e "$DEST" ]; then
    echo "error: $DEST already exists — patch it instead of scaffolding over it" >&2
    exit 1
fi

TITLE="$(printf '%s' "$SLUG" | awk '{gsub(/[-_]/," "); n=split($0,a," "); for(i=1;i<=n;i++){printf "%s%s", toupper(substr(a[i],1,1)), substr(a[i],2); if(i<n) printf " "}}')"
AUTHOR="${USER:-hermes}"

mkdir -p "$DEST/references" "$DEST/scripts"
sed -e "s/__SLUG__/$SLUG/g" \
    -e "s/__TITLE__/$TITLE/g" \
    -e "s/__CATEGORY__/$CATEGORY/g" \
    -e "s/__AUTHOR__/$AUTHOR/g" \
    "$TEMPLATE" > "$DEST/SKILL.md"

printf 'scaffolded %s\n' "$DEST/SKILL.md"
printf 'next: fill the body, then run\n  python3 %s/validate_skill.py "%s"\n' "$(cd "$(dirname "$0")" && pwd)" "$DEST"
