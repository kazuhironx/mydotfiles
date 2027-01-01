# Environment shared by zsh (~/.zshrc) and bash (~/.bashrc).
# POSIX sh only, silent, and safe to source repeatedly: bash also reads it for
# non-interactive ssh commands, where any output would break scp / rsync.

# Rebuild PATH as "our dirs first, then whatever was inherited", keeping the
# first occurrence of each. No $IFS splitting: zsh does not split unquoted vars.
__env_rest="$HOME/dev/bin:$HOME/.local/bin:$HOME/.cargo/bin:$HOME/go/bin:/usr/local/sbin:/usr/local/bin:/usr/local/go/bin:/usr/sbin:/usr/bin:/sbin:/bin:$PATH:"
__env_path=
while [ -n "$__env_rest" ]; do
    __env_dir="${__env_rest%%:*}"
    __env_rest="${__env_rest#*:}"
    [ -n "$__env_dir" ] || continue
    case ":$__env_path:" in
        *":$__env_dir:"*) ;;
        *) __env_path="${__env_path:+$__env_path:}$__env_dir" ;;
    esac
done
export PATH="$__env_path"
unset __env_rest __env_path __env_dir

# 未生成の locale を指すと C 扱いになり、less が UTF-8 を <E3> のバイナリ表示にするため、無ければ C.utf8 に落とす。
if locale -a 2>/dev/null | grep -qix 'en_US.utf-\?8'; then
    export LANG=en_US.utf8
else
    export LANG=C.utf8
fi
export LC_TIME=C
# -a emacs だと server 不在時に -nw が引き継がれず GUI が開いて端末が待ち続けるため、daemon を自動起動させる。
# -a "" は EDITOR をシェルを通さず分割する呼び出し元 (Claude Code 等) で "" が文字どおり渡るので env で指定する
export ALTERNATE_EDITOR=''
export EDITOR='emacsclient -nw'

# machine-local env vars, not tracked by dotfiles
if [ -f "$HOME/.env.local" ]; then
    . "$HOME/.env.local"
fi
