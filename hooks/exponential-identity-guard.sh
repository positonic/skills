#!/usr/bin/env bash
# PreToolUse/Bash: block an Exponential CLI call that runs as the person.
#
# The CLI finds its token from HOME. Agents call it with the agent home as
# HOME, so their writes are attributed to the agent. A call without that
# prefix does not fail: it writes as the person who runs the session. This
# hook makes that call fail with the fix in the message.
#
# Does nothing until an agent token is installed (see lib.sh).
set -uo pipefail
. "$(dirname "$0")/lib.sh"

agent_token_installed || exit 0

input=$(cat)
cmd=$(jq -r '.tool_input.command // empty' <<<"$input" 2>/dev/null) || exit 0
[[ -z "$cmd" ]] && exit 0

# Blank out calls that already carry the prefix, in the spellings a caller
# might write.
stripped=$(AGENT_HOME="$AGENT_HOME" perl -pe 's{HOME=(?:\Q$ENV{AGENT_HOME}\E|~/\.config/agent-homes/claude|\$HOME/\.config/agent-homes/claude)\s+exponential\b}{__PREFIXED__}g' <<<"$cmd")

# After the person's typed yes (exponential-decision-consent.sh), the
# person's own `decisions confirm` passes in this session for 15 minutes.
if [[ -f "$CONSENT_FILE" ]]; then
  session=$(jq -r '.session_id // empty' <<<"$input" 2>/dev/null)
  read -r consent_session consent_at < "$CONSENT_FILE"
  if [[ -n "$session" && "$session" == "$consent_session" ]] && (( $(date +%s) - consent_at < 900 )); then
    stripped=$(perl -pe 's{(^|[;&|(]|\$\(|&&|\|\|)(\s*)exponential\s+decisions\s+confirm\b}{$1$2__CONSENTED__}g' <<<"$stripped")
  fi
fi

# Anything still calling `exponential` in command position is unprefixed.
# A bare backtick is not a command-position marker: markdown inline code is
# far more common than legacy `cmd` substitution, and counting it would block
# commands that only mention the CLI in their text.
if grep -qE '(^|[;&|(]|\$\(|&&|\|\|)[[:space:]]*exponential([[:space:]]|$)' <<<"$stripped"; then
  jq -cn --arg home "$AGENT_HOME" '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:"deny",permissionDecisionReason:("Unprefixed `exponential` call. Without the HOME= prefix it runs as your personal Exponential account, and what it writes is attributed to you, not to the agent. Re-run as: HOME=" + $home + " exponential ...")}}'
  exit 0
fi

exit 0
