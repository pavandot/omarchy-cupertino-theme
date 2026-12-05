#!/usr/bin/env bash
# Enable Cupertino's Liquid Glass look (blur, shadows, hairline borders, rounding).
set -euo pipefail

src="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/cupertino-glass.lua"
dest="$HOME/.config/hypr/cupertino-glass.lua"
conf="$HOME/.config/hypr/hyprland.lua"
line='require("hypr.cupertino-glass")'
comment='-- Cupertino theme: Liquid Glass blur, shadows, hairline borders.'
toggles='require("default.hypr.toggles")'

cp -- "$src" "$dest"

# Omarchy loads its Appearance toggles (Sharp/Rounded corners, Gaps Off, Glassy
# Windows, Animations Off) after every theme, so the glass goes in just above
# them, the place a theme's own Hyprland config takes. Older installs appended
# it below them, which overrode those toggles; move it.
line_no=$(grep -nxF "$line" "$conf" | head -1 | cut -d: -f1 || true)
toggles_no=$(grep -nxF "$toggles" "$conf" | head -1 | cut -d: -f1 || true)

if [[ -n $toggles_no && ( -z $line_no || $line_no -gt $toggles_no ) ]]; then
  cp -- "$conf" "$conf.bak.$(date +%s)"
  tmp=$(mktemp)
  awk -v line="$line" -v comment="$comment" -v toggles="$toggles" '
    $0 == line || $0 == comment { next }
    { lines[++n] = $0 }
    END {
      while (n > 0 && lines[n] ~ /^[[:space:]]*$/) n--
      for (i = 1; i <= n; i++) if (lines[i] == toggles) { at = i; break }
      while (at > 1 && lines[at - 1] ~ /^[[:space:]]*--/) at--
      for (i = 1; i <= n; i++) {
        if (i == at) { print comment; print line; print "" }
        print lines[i]
      }
    }
  ' "$conf" >"$tmp"
  cat -- "$tmp" >"$conf"
  rm -f -- "$tmp"
elif [[ -z $line_no ]]; then
  printf '\n%s\n%s\n' "$comment" "$line" >>"$conf"
fi

hyprctl reload >/dev/null
errors=$(hyprctl configerrors)
if [[ -n ${errors//[[:space:]]/} ]]; then
  echo "$errors" >&2
  exit 1
fi

# The Omarchy shell reads corner rounding at startup.
omarchy restart shell >/dev/null 2>&1 || true
echo "Liquid Glass enabled."
