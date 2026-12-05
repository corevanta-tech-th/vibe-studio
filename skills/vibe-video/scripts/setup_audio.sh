#!/usr/bin/env bash
# Optional audio engines for scripts/soundtrack.py (it falls back to built-in synthesis without them).
set -e
pip install --break-system-packages -q "earshot @ git+https://github.com/Leonxlnx/earshot" 2>/dev/null || pip install -q "earshot @ git+https://github.com/Leonxlnx/earshot"
[ -d "$HOME/sfxwright" ] || git clone -q --depth 1 https://github.com/m4bwav/sfxwright "$HOME/sfxwright"
earshot sfx list >/dev/null && echo "earshot ok ($(earshot sfx list | head -1))"
python3 "$HOME/sfxwright/skills/sfxwright/scripts/sfx.py" doctor >/dev/null && echo "sfxwright ok ($HOME/sfxwright)"
