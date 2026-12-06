#!/bin/sh
set -eu

usage() {
  cat <<'EOF'
用法: sh install.sh [选项]

  --project DIR   安装到指定项目（默认当前目录）
  --agents LIST   all 或逗号分隔的 generic,codex,claude,cursor,gemini（默认 all）
  --dry-run       只打印将要执行的操作
  --uninstall     移除本脚本安装的内容
  -h, --help      显示帮助

安装内容：把技能复制到 DIR/.harness/skills/minority-harness-engineering，
并按需写入 AGENTS.md、GEMINI.md、.claude/skills、.cursor/rules 指针。
EOF
}

AGENTS="all"
PROJECT=$(pwd)
DRY_RUN=0
UNINSTALL=0

while [ $# -gt 0 ]; do
  case "$1" in
    --project)
      [ $# -ge 2 ] || { echo "缺少 --project 的值" >&2; exit 2; }
      PROJECT=$2
      shift 2
      ;;
    --agents)
      [ $# -ge 2 ] || { echo "缺少 --agents 的值" >&2; exit 2; }
      AGENTS=$2
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --uninstall)
      UNINSTALL=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "未知参数: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
SOURCE="$SCRIPT_DIR/skills/minority-harness-engineering"
[ -f "$SOURCE/SKILL.md" ] || { echo "找不到技能源: $SOURCE" >&2; exit 2; }

if [ "$AGENTS" != "all" ]; then
  for agent in $(printf '%s' "$AGENTS" | tr ',' ' '); do
    case "$agent" in
      generic|codex|claude|cursor|gemini) ;;
      *)
        echo "未知智能体: $agent" >&2
        exit 2
        ;;
    esac
  done
fi

[ -d "$PROJECT" ] || { echo "项目目录不存在: $PROJECT" >&2; exit 2; }
PROJECT=$(CDPATH= cd -- "$PROJECT" && pwd)

MANIFEST_REL=".harness/install-manifest.txt"
MANIFEST="$PROJECT/$MANIFEST_REL"
SKILL_DEST_REL=".harness/skills/minority-harness-engineering"
SKILL_DEST="$PROJECT/$SKILL_DEST_REL"

run() {
  if [ "$DRY_RUN" -eq 1 ]; then
    echo "[dry-run] $*"
  else
    "$@"
  fi
}

note() {
  if [ "$DRY_RUN" -eq 1 ]; then
    echo "[dry-run] $*"
  else
    echo "$*"
  fi
}

upsert_block() {
  file=$1
  block=$2
  begin=$3
  end=$4
  tmp=$(mktemp)
  if [ -f "$file" ]; then
    awk -v b="$begin" -v e="$end" -v block="$block" '
      $0 == b { print; while ((getline line < block) > 0) print line; skip = 1; found = 1; next }
      $0 == e { skip = 0; print; next }
      !skip { print }
      END {
        if (!found) {
          print b
          while ((getline line < block) > 0) print line
          print e
        }
      }
    ' "$file" > "$tmp"
  else
    {
      echo "$begin"
      cat "$block"
      echo "$end"
    } > "$tmp"
  fi
  mv "$tmp" "$file"
}

remove_block() {
  file=$1
  begin=$2
  end=$3
  [ -f "$file" ] || return 0
  tmp=$(mktemp)
  awk -v b="$begin" -v e="$end" '
    $0 == b { skip = 1; next }
    $0 == e { skip = 0; next }
    !skip { print }
  ' "$file" > "$tmp"
  if [ -s "$tmp" ]; then
    mv "$tmp" "$file"
  else
    rm -f "$tmp" "$file"
  fi
}

has_agent() {
  case ",$AGENTS," in
    *",all,"*) return 0 ;;
    *",$1,"*) return 0 ;;
    *) return 1 ;;
  esac
}

if [ "$UNINSTALL" -eq 1 ]; then
  if [ ! -f "$MANIFEST" ]; then
    echo "未找到安装记录: $MANIFEST" >&2
    exit 1
  fi
  while IFS='|' read -r kind path; do
    [ -n "${kind:-}" ] || continue
    case "$kind" in
      block)
        if [ "$DRY_RUN" -eq 1 ]; then
          note "移除 $path 中的引导块"
        else
          remove_block "$PROJECT/$path" "<!-- harness:begin minority-harness-engineering -->" "<!-- harness:end minority-harness-engineering -->"
        fi
        ;;
      created-block|adapter)
        run rm -f "$PROJECT/$path"
        ;;
      copy)
        run rm -rf "$PROJECT/$path"
        ;;
    esac
  done < "$MANIFEST"
  run rm -f "$MANIFEST"
  note "已卸载 minority-harness-engineering"
  exit 0
fi

TMP_MANIFEST=$(mktemp)
record() {
  printf '%s|%s\n' "$1" "$2" >> "$TMP_MANIFEST"
}

note "安装 minority-harness-engineering 到 $PROJECT"
run rm -rf "$SKILL_DEST"
run mkdir -p "$(dirname "$SKILL_DEST")"
run cp -R "$SOURCE" "$SKILL_DEST"
record copy "$SKILL_DEST_REL"

install_block() {
  target=$1
  snippet=$2
  if [ -f "$PROJECT/$target" ]; then
    run upsert_block "$PROJECT/$target" "$snippet" "<!-- harness:begin minority-harness-engineering -->" "<!-- harness:end minority-harness-engineering -->"
    record block "$target"
  else
    run upsert_block "$PROJECT/$target" "$snippet" "<!-- harness:begin minority-harness-engineering -->" "<!-- harness:end minority-harness-engineering -->"
    record created-block "$target"
  fi
}

if has_agent generic || has_agent codex; then
  install_block "AGENTS.md" "$SCRIPT_DIR/adapters/AGENTS.md.snippet"
fi

if has_agent gemini; then
  install_block "GEMINI.md" "$SCRIPT_DIR/adapters/gemini/GEMINI.md.snippet"
fi

if has_agent claude; then
  target=".claude/skills/minority-harness-engineering/SKILL.md"
  note "写入 $target"
  if [ "$DRY_RUN" -eq 0 ]; then
    mkdir -p "$(dirname "$PROJECT/$target")"
    sed 's|@SKILL_REL@|../../../.harness/skills/minority-harness-engineering/SKILL.md|g' \
      "$SCRIPT_DIR/adapters/claude/minority-harness-engineering.md" > "$PROJECT/$target"
  fi
  record adapter "$target"
fi

if has_agent cursor; then
  target=".cursor/rules/minority-harness-engineering.mdc"
  note "写入 $target"
  if [ "$DRY_RUN" -eq 0 ]; then
    mkdir -p "$(dirname "$PROJECT/$target")"
    sed 's|@SKILL_REL@|.harness/skills/minority-harness-engineering/SKILL.md|g' \
      "$SCRIPT_DIR/adapters/cursor/minority-harness-engineering.mdc" > "$PROJECT/$target"
  fi
  record adapter "$target"
fi

if [ "$DRY_RUN" -eq 0 ]; then
  mkdir -p "$(dirname "$MANIFEST")"
  mv "$TMP_MANIFEST" "$MANIFEST"
else
  rm -f "$TMP_MANIFEST"
fi

note "完成。验证: python3 $SKILL_DEST_REL/scripts/lint_portability.py"
