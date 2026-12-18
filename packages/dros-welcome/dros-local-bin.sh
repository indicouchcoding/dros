# DrOS: put per-user programs (~/.local/bin) on PATH. Claude Code's official installer
# and pip --user install there.
case ":${PATH}:" in
    *":${HOME}/.local/bin:"*) ;;
    *) PATH="${HOME}/.local/bin:${PATH}"; export PATH ;;
esac
