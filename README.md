# Dotfiles

macOS. Run `./install.sh` from repo root. Installs brew, packages from `Brewfile`, zsh, oh-my-zsh, tpm, stows configs.

Machine-specific shell config goes in `~/.zshrc.local` (gitignored).

Insecure dir warning on macOS:
```
compaudit | xargs -I{} sudo chown -R $(whoami) "{}"
compaudit | xargs -I{} sudo chmod -R go-w "{}"
```

## Rex prefs

Export (this Mac), then strip machine-specific keys:
```
defaults export com.superlogical.rex rex-prefs.plist
python3 -I - <<'PY'
import plistlib
p='rex-prefs.plist'
d=plistlib.load(open(p,'rb'))
drop=lambda k: k.startswith(('NSWindow Frame','NSSplitView','NSToolbar','NSNavPanel','NSOSP','SULast','SUUpdateGroup','SUHasLaunched','rex.local-server','rex.sync.hosts','RexSync.')) or k in('Workspace.lastFocusedSession','Workspace.programActivitySeen')
plistlib.dump({k:v for k,v in d.items() if not drop(k)},open(p,'wb'),fmt=plistlib.FMT_XML)
PY
```

Import (other Mac), with Rex quit:
```
osascript -e 'quit app "Rex"'
defaults import com.superlogical.rex rex-prefs.plist
killall cfprefsd
```
