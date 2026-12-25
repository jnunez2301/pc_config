"""What the shell is made of."""

FALLBACK_FOLDER = "fallback"
# A repository that no longer exists makes git ask for a password. An empty
# GIT_ASKPASS also prevents the password window of KDE.
NO_QUESTIONS = {"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": ""}
OH_MY_ZSH = ".oh-my-zsh"
# Repository, and its folder in the home folder.
CLONES = (
    ("https://github.com/ohmyzsh/ohmyzsh", OH_MY_ZSH),
    (
        "https://github.com/zsh-users/zsh-autosuggestions",
        f"{OH_MY_ZSH}/custom/plugins/zsh-autosuggestions",
    ),
    (
        "https://github.com/zsh-users/zsh-syntax-highlighting",
        f"{OH_MY_ZSH}/custom/plugins/zsh-syntax-highlighting",
    ),
)
ZSH = "/usr/bin/zsh"
