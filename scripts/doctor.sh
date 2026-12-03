#!/usr/bin/env bash
#
# Diagnose an install of the SEO & GEO Consultant plugin and name the fix.
#
# Run from anywhere:
#   curl -fsSL https://raw.githubusercontent.com/opsach/seo/main/scripts/doctor.sh | bash
#
# Or from a clone:
#   ./scripts/doctor.sh
#
# Every check that fails prints the exact command that repairs it. Exit code is
# 0 when the plugin is usable, 1 when something needs fixing.

set -uo pipefail   # deliberately NOT -e: a failing probe is a finding, not a crash

SKILL="seo-geo-consultant"
# What a complete, current install contains. verify.py fails when these drift.
AGENTS_EXPECTED=12
COMMANDS_EXPECTED=4
REFS_EXPECTED=16
MARKET="opsach-seo"
REPO="opsach/seo"
RAW="https://raw.githubusercontent.com/opsach/seo/main/scripts/install.sh"

# One canonical repair string. Every file-level defect below has the same cure --
# reinstalling replaces the tree wholesale -- so they must dedupe to one plan line.
REINSTALL="curl -fsSL $RAW | bash -s -- --user   (replaces a broken or partial install)"

# The two install routes are alternatives, not layers: the marketplace registers a
# plugin, install.sh copies plain files and never touches the plugin system. Section 4
# therefore runs before section 5, and section 5 reads its verdict -- an unregistered
# marketplace is a finding only when no complete file install exists. Getting this
# backwards told users with a working install to add a second copy of it.
STANDALONE_FOUND=0   # a file-route copy exists, complete or not
STANDALONE_OK=0      # ...and it passed every file check
PLUGIN_INSTALLED=0   # the marketplace route is in use -- commands are namespaced

problems=0
blockers=0
fix_lines=()

pass() { printf '  ok    %s\n' "$1"; }
info() { printf '        %s\n' "$1"; }
warn() { printf '  warn  %s\n' "$1"; problems=$((problems + 1)); }
fail() { printf '  FAIL  %s\n' "$1"; problems=$((problems + 1)); }
blocker() { printf '  FAIL  %s\n' "$1"; problems=$((problems + 1)); blockers=$((blockers + 1)); }
# Several checks can fail for one underlying cause (a half-copied install trips
# agents, commands and references at once). Print the remedy against each finding,
# but list it only once in the final plan -- a plan that repeats "reinstall" five
# times reads as five separate jobs.
remedy() {
  printf '        -> %s\n' "$1"
  case "${fix_seen:-}" in
    *"<$1>"*) return ;;
  esac
  fix_seen="${fix_seen:-}<$1>"
  fix_lines[${#fix_lines[@]}]="$1"
}

echo
echo "SEO & GEO Consultant -- install doctor"
echo "======================================"

# ------------------------------------------------------------- 1. environment
echo
echo "1. Environment"
pass "os: $(uname -s 2>/dev/null || echo unknown) $(uname -m 2>/dev/null || true)"
pass "shell: ${BASH_VERSION:-unknown bash}"
pass "cwd: $PWD"

# ----------------------------------------------------------- 2. prerequisites
echo
echo "2. Prerequisites"

if command -v git >/dev/null 2>&1; then
  pass "git present ($(git --version 2>/dev/null | head -1))"
else
  blocker "git not found"
  remedy "install git -- https://git-scm.com/downloads (marketplace installs clone over git)"
fi

if command -v python3 >/dev/null 2>&1; then
  pass "python3 present ($(python3 --version 2>&1))"
elif command -v python >/dev/null 2>&1 && python -c 'import sys; sys.exit(0 if sys.version_info[0]==3 else 1)' 2>/dev/null; then
  warn "python3 not on PATH, but 'python' is Python 3"
  remedy "live-site audits call 'python3' by name -- alias it or install python3 from python.org"
else
  warn "python3 not found"
  remedy "install Python 3 -- https://www.python.org/downloads (needed only for live-site audits)"
fi

if command -v curl >/dev/null 2>&1; then
  pass "curl present"
else
  warn "curl not found (only needed for the one-line installer)"
fi

# --------------------------------------------------------- 3. claude code cli
echo
echo "3. Claude Code CLI"

CLAUDE_OK=0
if command -v claude >/dev/null 2>&1; then
  CLAUDE_RAW="$(claude --version 2>&1 | head -1)"
  CLAUDE_VER="$(printf '%s' "$CLAUDE_RAW" | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -1)"
  MAJOR="${CLAUDE_VER%%.*}"
  if [ -z "$CLAUDE_VER" ]; then
    warn "claude found but version unreadable: $CLAUDE_RAW"
  elif [ "${MAJOR:-0}" -lt 2 ] 2>/dev/null; then
    blocker "claude $CLAUDE_VER is too old -- 'claude plugin' needs 2.x"
    remedy "npm install -g @anthropic-ai/claude-code@latest"
  else
    pass "claude $CLAUDE_VER at $(command -v claude)"
    CLAUDE_OK=1
  fi
else
  warn "claude CLI not on PATH"
  info "not fatal: the plugin also installs as plain files (section 5)"
  remedy "npm install -g @anthropic-ai/claude-code   (then reopen your terminal so PATH updates)"
fi

# ----------------------------------------------------------- 4. files on disk
echo
echo "4. Installed files"

FOUND=""       # directory holding a usable copy
FOUND_KIND=""  # how it got there: "plugin" (marketplace) or "standalone" (install.sh)
FILES_OK=1
# CLAUDE_CONFIG_DIR relocates everything Claude Code reads at user level, including
# the plugin cache. Searching only ~/.claude reports "nothing installed" for a working
# install and prescribes a second copy on top of it.
CFG="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
for d in "${CLAUDE_PLUGIN_ROOT:-}" "$PWD/.claude" "$CFG" "$HOME/.claude"; do
  if [ -n "$d" ] && [ -f "$d/skills/$SKILL/SKILL.md" ]; then
    FOUND="$d"
    if [ "$d" = "${CLAUDE_PLUGIN_ROOT:-}" ]; then
      FOUND_KIND="plugin"
    else
      FOUND_KIND="standalone"; STANDALONE_FOUND=1
    fi
    break
  fi
done
if [ -z "$FOUND" ]; then
  for cache in "$CFG/plugins/cache" "$HOME/.claude/plugins/cache"; do
    [ -d "$cache" ] || continue
    CACHED="$(find "$cache" -type f -name SKILL.md -path "*$SKILL*" 2>/dev/null | head -1)"
    [ -n "$CACHED" ] && { FOUND="$(cd "$(dirname "$CACHED")/../.." && pwd)"; FOUND_KIND="plugin"; break; }
  done
fi

if [ -n "$FOUND" ]; then
  pass "found at $FOUND"
  agents=$(ls "$FOUND"/agents/seo-*.md 2>/dev/null | wc -l | tr -d ' ')
  cmds=$(ls "$FOUND"/commands/*.md 2>/dev/null | wc -l | tr -d ' ')
  refs=$(ls "$FOUND/skills/$SKILL/references"/*.md 2>/dev/null | wc -l | tr -d ' ')

  # Fewer files than the current release ships means a partial copy or an older
  # version; reinstalling cures both.
  [ "${agents:-0}" -ge "$AGENTS_EXPECTED" ] && pass "agents: $agents (expected $AGENTS_EXPECTED)" || {
    fail "agents: ${agents:-0} (the current release has $AGENTS_EXPECTED -- partial copy or older version)"
    remedy "$REINSTALL"; FILES_OK=0; }
  [ "${cmds:-0}" -ge "$COMMANDS_EXPECTED" ] && pass "commands: $cmds (expected $COMMANDS_EXPECTED)" || {
    fail "commands: ${cmds:-0} (expected $COMMANDS_EXPECTED)"
    remedy "$REINSTALL"; FILES_OK=0; }
  [ "${refs:-0}" -ge "$REFS_EXPECTED" ] && pass "references: $refs (expected $REFS_EXPECTED)" || {
    fail "references: ${refs:-0} (the current release has $REFS_EXPECTED -- partial copy or older version)"
    remedy "$REINSTALL"; FILES_OK=0; }

  if [ -d "$FOUND/skills/$SKILL/$SKILL" ]; then
    fail "nested install detected: $FOUND/skills/$SKILL/$SKILL"
    remedy "$REINSTALL"
    FILES_OK=0
  fi

  PROBE=""
  for p in "$FOUND/scripts/seo-probe.py" "$FOUND/../scripts/seo-probe.py"; do
    [ -f "$p" ] && { PROBE="$p"; break; }
  done
  if [ -n "$PROBE" ]; then
    pass "evidence collector: $PROBE"
    SCAN="$(dirname "$PROBE")/seo-scan.py"
    if [ ! -f "$SCAN" ]; then
      warn "seo-scan.py not found next to seo-probe.py -- /seo-fix cannot score or verify"
      remedy "$REINSTALL"
    elif command -v python3 >/dev/null 2>&1 && ! python3 "$SCAN" --help >/dev/null 2>&1; then
      warn "seo-scan.py is present but does not run: python3 $SCAN --help"
      remedy "$REINSTALL"
    else
      pass "scanner: $SCAN"
    fi
  else
    warn "seo-probe.py not found -- live-site audits have no evidence collector"
    remedy "$REINSTALL"
  fi

  # A complete standalone tree is a finished install, not a half-done plugin one.
  [ "$FOUND_KIND" = "standalone" ] && [ "$FILES_OK" = 1 ] && STANDALONE_OK=1
else
  blocker "no installed copy found in CLAUDE_PLUGIN_ROOT, ./.claude, $CFG, ~/.claude, or the plugin cache"
  remedy "curl -fsSL $RAW | bash -s -- --user   (installs without the plugin system)"
fi

# ---------------------------------------------------- 5. marketplace + plugin
echo
echo "5. Marketplace and plugin registration"

# Removing the file copy is scope-specific: ~/.claude came from --user, anything
# else came from --target <project>.
if [ "${FOUND:-}" = "$CFG" ] || [ "${FOUND:-}" = "$HOME/.claude" ]; then
  DROP_FILES="curl -fsSL $RAW | bash -s -- --user --uninstall"
else
  DROP_FILES="curl -fsSL $RAW | bash -s -- --uninstall --target $(dirname "${FOUND:-/nonexistent}")"
fi

if [ "$CLAUDE_OK" = 1 ]; then
  MKT="$(claude plugin marketplace list 2>&1)"
  if printf '%s' "$MKT" | grep -q "$MARKET"; then
    pass "marketplace '$MARKET' is registered"

    PLG="$(claude plugin list 2>&1)"
    if printf '%s' "$PLG" | grep -q "$SKILL"; then
      pass "plugin '$SKILL' is installed"
      PLUGIN_INSTALLED=1
      if printf '%s' "$PLG" | grep -qi "disabled"; then
        fail "plugin appears disabled"
        remedy "claude plugin enable $SKILL"
      fi
      # Both routes at once is the one state that genuinely needs fixing here:
      # every session loads the skill, the agents and the commands twice.
      if [ "$STANDALONE_OK" = 1 ]; then
        warn "a second, plain-file copy is installed at $FOUND -- both will load"
        remedy "$DROP_FILES   (keep the marketplace copy; it updates in place)"
      fi
    elif [ "$STANDALONE_FOUND" = 1 ]; then
      info "plugin not registered -- expected; section 4 found a file install"
    else
      fail "plugin '$SKILL' is NOT installed"
      remedy "claude plugin install $SKILL@$MARKET"
    fi
  elif [ "$STANDALONE_FOUND" = 1 ]; then
    # Broken or not, the file route is the one this user is on, and section 4 has
    # already prescribed its repair. Registering a marketplace fixes nothing here.
    info "marketplace '$MARKET' not registered -- expected, and not a problem: the file"
    info "install found in section 4 is the route that bypasses the plugin system"
  elif [ -z "$FOUND" ]; then
    # Nothing anywhere. Section 4 already put the installer in the plan; the plugin
    # system is the *alternative* to it, so it stays out of the plan -- a user who
    # ran both lines would end up with two copies.
    info "marketplace '$MARKET' is not registered either"
    info "pick one route, not both. Section 4's installer needs no CLI and no"
    info "registration. To use the plugin system instead of it:"
    info "  claude plugin marketplace add $REPO"
    info "  claude plugin install $SKILL@$MARKET   (in that order -- installing"
    info "  first gives a misleading error telling you to run 'marketplace update')"
  else
    fail "marketplace '$MARKET' is NOT registered"
    info "installing before adding gives a misleading error that tells you to run"
    info "'marketplace update' -- that is wrong; you need 'marketplace add' first"
    remedy "claude plugin marketplace add $REPO"
    remedy "claude plugin install $SKILL@$MARKET   (in that order)"
  fi
else
  info "skipped -- no usable claude CLI"
fi

# --------------------------------------------------------------- 6. network
echo
echo "6. Network reachability"
if command -v git >/dev/null 2>&1; then
  if git ls-remote "https://github.com/$REPO.git" HEAD >/dev/null 2>&1; then
    pass "github.com/$REPO reachable over git"
  else
    blocker "cannot reach github.com/$REPO over git"
    remedy "check proxy/VPN/firewall -- marketplace installs and the installer both clone from GitHub"
  fi
else
  info "skipped -- git not installed"
fi

# --------------------------------------------------------------- 7. verdict
echo
echo "======================================"
if [ "$problems" -eq 0 ]; then
  # The two routes expose different command names. Telling a plugin user to run the
  # bare /seo-audit earns "Unknown command", which reads as the broken install this
  # doctor just certified as healthy.
  if [ "$PLUGIN_INSTALLED" = 1 ] && [ "$STANDALONE_OK" != 1 ]; then
    RUN_CMD="/$SKILL:seo-audit   (plugin commands are namespaced)"
  else
    RUN_CMD="/seo-audit"
  fi
  echo "VERDICT: healthy. Start a new Claude Code session and run $RUN_CMD"
  echo
  exit 0
fi

if [ "$blockers" -gt 0 ]; then
  echo "VERDICT: $problems problem(s), $blockers blocking."
else
  echo "VERDICT: $problems problem(s)."
fi
echo
# A warn can raise a problem without a matching remedy, so an empty plan is a
# legitimate state -- do not index an empty array under `set -u`.
if [ "${#fix_lines[@]}" -gt 0 ]; then
  echo "Run these in order:"
  echo
  n=1
  for line in "${fix_lines[@]}"; do
    printf '  %d. %s\n' "$n" "$line"
    n=$((n + 1))
  done
  echo
fi
echo "Components load at session start -- after fixing, quit Claude Code and reopen it."
echo "Still stuck? Open an issue at https://github.com/$REPO/issues and paste this output."
echo
exit 1
