#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "Usage: $0 <slug> \"<Title>\" [YYYY-MM-DD]" >&2
  exit 1
}

if [[ $# -lt 2 || $# -gt 3 ]]; then
  usage
fi

SLUG="$1"
TITLE="$2"
DATE="${3:-$(date +%F)}"

if [[ ! "$SLUG" =~ ^[a-z0-9-]+$ ]]; then
  echo "Error: slug must match ^[a-z0-9-]+$ (got '$SLUG')" >&2
  exit 1
fi

if [[ -z "$TITLE" ]]; then
  echo "Error: title must not be empty" >&2
  exit 1
fi

if [[ ! "$DATE" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]]; then
  echo "Error: date must be YYYY-MM-DD (got '$DATE')" >&2
  exit 1
fi

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BLOG_DIR="${REPO_ROOT}/docs/blogs"
README_FILE="${BLOG_DIR}/README.md"

max_num=0
for f in "${BLOG_DIR}"/post-[0-9][0-9]-*.md; do
  [[ -e "$f" ]] || continue
  base="$(basename "$f")"
  num_str="${base#post-}"
  num_str="${num_str%%-*}"
  num=$((10#$num_str))
  if (( num > max_num )); then
    max_num="$num"
  fi
done

next_num="$(printf '%02d' $((max_num + 1)))"
target_name="post-${next_num}-${SLUG}.md"
target_path="${BLOG_DIR}/${target_name}"

if [[ -e "$target_path" ]]; then
  echo "Error: target file already exists: $target_path" >&2
  exit 1
fi

last_blog_commit="$(git -C "$REPO_ROOT" log -n 1 --format='%H' -- 'docs/blogs/post-*.md' || true)"
if [[ -n "$last_blog_commit" ]]; then
  recent_commits="$(git -C "$REPO_ROOT" log --no-merges --oneline "${last_blog_commit}..HEAD" || true)"
else
  recent_commits="$(git -C "$REPO_ROOT" log --no-merges -n 15 --oneline || true)"
fi

{
  if [[ -n "$recent_commits" ]]; then
    echo "<!-- Recent commits since last blog post:"
    printf '%s\n' "$recent_commits"
    echo "-->"
    echo ""
  fi
  cat <<EOF
# ${TITLE}

**Tags:** linuxancestry, d3, react, python

<!-- Start with what prompted this work or what broke. -->

## What I was trying to do

<!-- Context, constraints, and the approach you chose. -->

## Where it got messy

<!-- The real challenges, errors, or surprises along the way and how you solved them. -->

## Where it landed

<!-- Outcome and what actually stuck with you. -->

**Last updated:** ${DATE}
EOF
} > "$target_path"

row="| ${next_num} | [${TITLE}](./${target_name}) | ${DATE} |"
tmp_readme="$(mktemp)"
awk -v new_row="$row" '
  /^\| [0-9][0-9] \| / { last_post_line = NR }
  { lines[NR] = $0 }
  END {
    for (i = 1; i <= NR; i++) {
      print lines[i]
      if (i == last_post_line) {
        print new_row
      }
    }
  }
' "$README_FILE" > "$tmp_readme"
mv "$tmp_readme" "$README_FILE"

echo "Created ${target_path} and indexed it in ${README_FILE}."
