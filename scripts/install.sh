#!/bin/sh
# Install Valcraft in Claude Code and Codex, or update it where it is
# installed.
#
# For each of the two CLIs on PATH, the script adds the valcraft marketplace
# from GitHub when it is missing, or refreshes it when it is present. Then it
# installs the valcraft plugin, or updates it. A marketplace that is already
# configured keeps its source and its ref. At the end the script prints what
# each CLI has installed, and warns when the two have different commits.
#
# Requires jq. A CLI that cannot report its state counts as a failure.
#
# Usage: sh scripts/install.sh [--dry-run]
#   --dry-run  print the commands instead of running them

set -u

repo=valzav/valcraft
marketplace=valcraft
plugin=valcraft@valcraft

dry_run=0
case "${1:-}" in
--dry-run) dry_run=1 ;;
"") ;;
-h | --help)
	awk 'NR > 1 && /^#/ { sub(/^# ?/, ""); print; next } NR > 1 { exit }' "$0"
	exit 0
	;;
*)
	printf 'unknown argument: %s\n' "$1" >&2
	exit 2
	;;
esac

if ! command -v jq >/dev/null 2>&1; then
	printf 'jq is required: install it, then run the script again\n' >&2
	exit 2
fi

failed=""
next=""

note() {
	next="$next  - $1
"
}

fail() {
	failed="$failed
  - $1"
}

run() {
	if [ "$dry_run" -eq 1 ]; then
		printf '  would run: %s\n' "$*"
		return 0
	fi
	printf '  $ %s\n' "$*"
	"$@"
}

# jq definitions for the filters below, run with jq -n. one reads the whole
# output and requires exactly one JSON value, so empty output and anything
# after the listing are errors. Each listing then checks that the JSON has the
# shape the script relies on; need() stops jq with an error when it does not,
# so an unexpected listing is never read as a missing install.
defs="def need(f): if f then . else error(\"unexpected JSON\") end;
def one: [inputs] | need(length == 1) | .[0];
def marketplace: \"$marketplace\";
def plugin: \"$plugin\";
def claude_marketplaces:
	need(type == \"array\" and all(.[]; (.name | type) == \"string\")) | .[];
def claude_plugins:
	need(type == \"array\" and all(.[]; (.id | type) == \"string\")) | .[];
def codex_marketplaces:
	need((.marketplaces | type) == \"array\" and all(.marketplaces[]; (.name | type) == \"string\"))
	| .marketplaces[];
def codex_plugins:
	need((.installed | type) == \"array\" and all(.installed[]; (.pluginId | type) == \"string\"))
	| .installed[];
"

# has FILTER COMMAND...: run COMMAND, which prints JSON, and test its output
# with the jq FILTER. Return 0 when the filter holds and 1 when it does not.
# Return 2 when COMMAND fails or its output does not have the expected shape.
has() {
	filter=$1
	shift
	if ! out=$("$@"); then
		printf '  failed: %s\n' "$*" >&2
		return 2
	fi
	printf '%s\n' "$out" | jq -ne "$defs one | ($filter)" >/dev/null
	rc=$?
	if [ "$rc" -gt 1 ]; then
		printf '  could not read the output of: %s\n' "$*" >&2
		return 2
	fi
	return "$rc"
}

# value FILTER COMMAND...: run COMMAND, which prints JSON, and print the
# result of the jq FILTER, which is empty when the filter selects nothing.
# Return 1 when COMMAND fails or its output does not have the expected shape.
value() {
	filter=$1
	shift
	if ! out=$("$@"); then
		printf '  failed: %s\n' "$*" >&2
		return 1
	fi
	if ! printf '%s\n' "$out" | jq -nr "$defs one | ($filter)"; then
		printf '  could not read the output of: %s\n' "$*" >&2
		return 1
	fi
}

install_claude() {
	has 'any(claude_marketplaces; .name == marketplace)' claude plugin marketplace list --json
	case $? in
	0) run claude plugin marketplace update "$marketplace" ;;
	1) run claude plugin marketplace add "$repo" ;;
	*) return 1 ;;
	esac || return 1
	has 'any(claude_plugins; .id == plugin)' claude plugin list --json
	case $? in
	0) run claude plugin update "$plugin" ;;
	1) run claude plugin install "$plugin" ;;
	*) return 1 ;;
	esac
}

# Codex installs and updates with one command. `plugin add` copies the
# marketplace snapshot into its cache even when the version is unchanged.
install_codex() {
	has 'any(codex_marketplaces; .name == marketplace)' codex plugin marketplace list --json
	case $? in
	0) run codex plugin marketplace upgrade "$marketplace" ;;
	1) run codex plugin marketplace add "$repo" ;;
	*) return 1 ;;
	esac || return 1
	run codex plugin add "$plugin"
}

have_claude=0
have_codex=0
command -v claude >/dev/null 2>&1 && have_claude=1
command -v codex >/dev/null 2>&1 && have_codex=1

if [ "$have_claude" -eq 0 ] && [ "$have_codex" -eq 0 ]; then
	printf 'neither claude nor codex is on PATH\n' >&2
	exit 1
fi

claude_ok=0
if [ "$have_claude" -eq 1 ]; then
	printf 'Claude Code\n'
	if install_claude; then
		claude_ok=1
		note "Claude Code: restart open sessions, or run /reload-plugins in each"
	else
		fail "Claude Code: install or update failed"
	fi
else
	printf 'Claude Code: skipped, claude is not on PATH\n'
fi

codex_ok=0
if [ "$have_codex" -eq 1 ]; then
	printf 'Codex\n'
	if install_codex; then
		codex_ok=1
		note "Codex: start a new session"
	else
		fail "Codex: install or update failed"
	fi
else
	printf 'Codex: skipped, codex is not on PATH\n'
fi

# What each CLI has installed. Claude Code reports the commit as the version,
# because the plugin's Claude manifest has no version field. Codex reports the
# manifest version, so its commit comes from the marketplace snapshot.
printf '\nInstalled:\n'

claude_rev=""
if [ "$have_claude" -eq 1 ]; then
	if claude_rev=$(value 'claude_plugins | select(.id == plugin)
		| need((.version | type) == "string") | .version' claude plugin list --json); then
		printf '  Claude Code: %s\n' "${claude_rev:-not installed}"
		if [ -z "$claude_rev" ] && [ "$claude_ok" -eq 1 ] && [ "$dry_run" -eq 0 ]; then
			fail "Claude Code: valcraft is not listed after the run"
		fi
	else
		claude_rev=""
		printf '  Claude Code: unknown\n'
		fail "Claude Code: could not read the installed version"
	fi
fi

codex_rev=""
if [ "$have_codex" -eq 1 ]; then
	codex_read=1
	# The listing is limited to this marketplace: without the limit Codex also
	# asks its remote marketplaces, which took 86 seconds when measured.
	codex_version=$(value 'codex_plugins | select(.pluginId == plugin)
		| need((.version | type) == "string") | .version' codex plugin list --json -m "$marketplace") || codex_read=0
	codex_root=$(value 'codex_marketplaces | select(.name == marketplace)
		| need((.root | type) == "string") | .root' codex plugin marketplace list --json) || codex_read=0
	# An installed plugin needs its marketplace root, whose commit it carries.
	# An empty root must not reach git -C, which would read the current folder.
	if [ "$codex_read" -eq 1 ] && [ -n "$codex_version" ]; then
		if [ -z "$codex_root" ] || ! codex_rev=$(git -C "$codex_root" rev-parse HEAD); then
			codex_read=0
		fi
	fi
	if [ "$codex_read" -eq 0 ]; then
		codex_rev=""
		printf '  Codex: unknown\n'
		fail "Codex: could not read the installed version and commit"
	elif [ -n "$codex_version" ]; then
		printf '  Codex: %s, commit %.12s\n' "$codex_version" "$codex_rev"
	else
		printf '  Codex: not installed\n'
		if [ "$codex_ok" -eq 1 ] && [ "$dry_run" -eq 0 ]; then
			fail "Codex: valcraft is not listed after the run"
		fi
	fi
fi

if [ -n "$claude_rev" ] && [ -n "$codex_rev" ]; then
	case $codex_rev in
	"$claude_rev"*) ;;
	*)
		printf '\nWarning: Claude Code and Codex have different commits of valcraft.\n'
		printf 'A Codex marketplace added with --ref stays on that ref. To follow main in Codex, run:\n'
		printf '  codex plugin marketplace remove %s\n' "$marketplace"
		printf '  codex plugin marketplace add %s\n' "$repo"
		printf '  codex plugin add %s\n' "$plugin"
		;;
	esac
fi

printf '\n'
if [ -n "$next" ]; then
	printf 'Next steps:\n%s' "$next"
fi
if [ -n "$failed" ]; then
	printf 'Failed:%s\n' "$failed" >&2
	exit 1
fi
