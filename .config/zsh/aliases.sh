export EDITOR=nvim
export LC_ALL=en_US.UTF-8
export LANG=en_US.UTF-8
export CLAUDE_CODE_DISABLE_ADAPTIVE_THINKING=1
export CLAUDE_CODE_PLUGIN_DIRS="$HOME/dotfiles/.claude/mods/copy-code:$HOME/dotfiles/.claude/mods/gut-comments"
unset CLAUDE_CODE_OAUTH_TOKEN

source <(fzf --zsh)
HISTFILE=~/.zsh_history
HISTSIZE=100000
SAVEHIST=100000
setopt appendhistory

# usage: git_clone_folder <repo> <folder>
git_clone_folder() {
  local repo=$1
  local name
  name=$(echo "$1" | awk -F'/' '{print $NF}' | sed 's/.git$//')
  local folder=$2
  git clone -n --depth=1 --filter=tree:0 "$repo"
  cd "$name" || exit 1
  git sparse-checkout set --no-cone "$folder"
  git checkout
}

alias tf=terraform
alias tg=terragrunt
alias q=exit
alias v=nvim
alias pn=pnpm
alias k=kubectl
alias f="kubectl logs -f"
alias d="kubectl describe"
