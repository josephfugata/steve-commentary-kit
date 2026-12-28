# Read by the shell tools (. tools/env.sh): the differences between a Mac and Windows (Git Bash) live here and in tools/oskit.py.
KIT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd); export PYTHONUTF8=1   # Windows would read Tagalog text in an old encoding
WIN=; case "$(uname)" in MINGW*|MSYS*|CYGWIN*) WIN=1;; esac
NICE="nice -n 10"; command -v nice >/dev/null || NICE=
PYX="${KIT_PY:-$KIT/.venv}/bin/python"; FONT=/System/Library/Fonts/Supplemental/Arial.ttf
if [ -n "$WIN" ]; then
  PYX="${KIT_PY:-$KIT/.venv}/Scripts/python.exe"; FONT='C\:/Windows/Fonts/arial.ttf'
  winpath() { # programs winget just installed, before the Claude app has been opened again
    local w d; w="$(cygpath -u "$LOCALAPPDATA")/Microsoft/WinGet"
    for d in "$w/Links" "$w"/Packages/*/ "$w"/Packages/*/*/bin "/c/Program Files/nodejs"; do d=${d%/}; [ -d "$d" ] && case ":$PATH:" in *":$d:"*) ;; *) PATH="$PATH:$d";; esac; done; export PATH; }
  winpath
  python3() { # the kit's own Python; Windows' "python3" is often only a link to the Store. Drops Windows line ends, so $(python3 ...) is clean
    local p=$PYX; [ -x "$p" ] || for p in python3 python ""; do [ -n "$p" ] && command "$p" -c "" >/dev/null 2>&1 && break; done
    [ -n "$p" ] || { echo "Python is not here yet: bash tools/setup.sh" >&2; return 127; }
    command "$p" "$@" | tr -d '\r'; return "${PIPESTATUS[0]}"; }
fi
