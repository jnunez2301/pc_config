# pc_config

Rebuilds my Fedora KDE workstation from a fresh install: packages, drivers,
dotfiles, KDE settings, shortcuts, panels, monitors and sound.

Made for Fedora 45 KDE (x86_64) on a Ryzen 9 9900X3D, RTX 5070 and two 1080p
monitors. Steps for hardware that is not present are skipped.

## New machine

1. Install **Fedora KDE Plasma Desktop** with Secure Boot disabled (the NVIDIA
   module is not signed), log in, then update and reboot:

   ```sh
   sudo dnf upgrade --refresh -y && sudo reboot
   ```

2. Get the repo, and copy the private files from the old machine:

   ```sh
   git clone https://github.com/jnunez2301/pc_config.git && cd pc_config
   # copy the old machine's pc_config/machine/local/ into machine/ here, and its ~/.ssh keys
   ```

3. From a terminal inside the Plasma session, start the guided setup:

   ```sh
   ./pc
   ```

4. Reboot, and run `./pc status`. It should report 0 pending changes.

Run it as your normal user. It asks for the sudo password when it needs it.

## Guided setup

`./pc` installs [uv](https://docs.astral.sh/uv/) if it is missing, and then:

1. Asks whether to set up everything, the same as last time, or what you choose.
2. When you choose, lists the parts (packages, applications, KDE, monitors...) and
   then what is inside each one: every package, application, extension, dotfile,
   shortcut and group of settings can be left out.
3. Shows what it would change on this machine, and changes nothing until you
   confirm.

What you leave out is remembered in `~/.config/pc-config/selection.json`, so the
commands below ignore it. Leaving something out does not uninstall it.

## Commands

| Command | What it does |
| --- | --- |
| `./pc` | Starts the guided setup. |
| `./pc status [step...]` | Shows what differs from the repository. Changes nothing. |
| `./pc apply [step...]` | Applies the differences without questions. Safe to repeat. |
| `./pc capture` | Copies live edits of tracked dotfiles back into the repository. |
| `./pc list` | Lists the steps. |

Naming a step runs it even if you left it out as a whole. If a step fails, the
others still run and the summary says which one to repeat. Dotfiles that get
replaced, and the old panel layout, are backed up to
`~/.local/state/pc-config/backup/`.

Exit codes: 0 done, 1 a step failed, 2 wrong usage, 3 `status` found differences.

### Logs

Each run writes a log to `~/.local/state/pc-config/log/`, with every command it
ran, how long it took and why something failed. Only you can read it, and the last
20 are kept. The output of the installers themselves is only shown on the terminal.

Add `-v` to any command to see the log while it runs: `./pc status -v`.

## Changing things

Everything that describes the machine is in `machine/`; `src/` only applies it.

| To change... | Edit |
| --- | --- |
| RPM packages | `machine/packages/dnf.txt` (or `rpm-urls.txt` if there is no repository) |
| Flatpaks, VSCodium extensions, Ollama models, bun and uv tools | the matching list in `machine/packages/` |
| RPM repositories | add a `.repo` file to `machine/config/yum.repos.d/` |
| A KDE setting | one line in `machine/config/kde/settings.conf` |
| A global shortcut | one line in `machine/config/kde/shortcuts.conf` |
| Panels | `PANELS` in `machine/config/kde/panels.js` |
| Monitors, sound cards, autostart | `machine/config/display.conf`, `audio.conf`, `autostart.txt` |
| A dotfile | put it in `machine/home/` under the same path as in `~` |

Then run `./pc apply`. In `dnf.txt` and `settings.conf`, the comment above a block
is its title in the guided setup. Removing a line stops tracking that item; it does not
uninstall anything.

- To find the line for a KDE setting, change it in System Settings and see which
  file in `~/.config` changed.
- Files ending in `.tmpl` have `@HOME@` replaced by the home folder.
- `machine/home-seed/` holds files that the applications rewrite themselves (OBS, Rancher
  Desktop). They are only copied when missing.

### Copies of the zsh plugins

Oh My Zsh and its two plugins are cloned from GitHub. If that fails, for example
because a repository moved, the copies in `machine/fallback/` are installed instead
and the summary says so. To replace the copies with your current versions:

```sh
for folder in ~/.oh-my-zsh ~/.oh-my-zsh/custom/plugins/zsh-*; do
  name=$(basename "$(git -C "$folder" remote get-url origin)" .git)
  git -C "$folder" archive --format=tar.gz -o "$PWD/machine/fallback/$name.tar.gz" HEAD
done
```

### Adding a step

Create `src/pc_config/<name>/<name>.py` and add it to `STEPS` in
`src/pc_config/steps.py`, in the place where it has to run. Check first, and make
every modification through `report.change`, which is what keeps `status` read-only:

```python
def apply_example(context: Context) -> None:
    """Turn on the example service."""
    if context.runner.succeeds("systemctl", "is-enabled", "example"):
        context.report.ok("example")
    else:
        enable = ("sudo", "systemctl", "enable", "--now", "example")
        context.report.change("enable example", lambda: context.runner.run(*enable))
```

## Development

```sh
uv run pytest --cov=pc_config --cov-branch --cov-fail-under=100
uv run mypy src tests end2end
uv run ruff check . && uv run ruff format --check .
```

These tests start no programs that change anything. The end-to-end tests run in a
throwaway Podman container and do not touch your machine either:

```sh
end2end/run.sh          # guided setup, dotfiles and KDE in a virtual desktop
end2end/run.sh system   # also repositories, codecs and package names
```

The NVIDIA driver, monitors, sound, network and tablet need real hardware, so only
the unit tests cover them.

## Private settings

This repository is public, so personal data lives in `machine/local/`, which git ignores:

| Path | Contents |
| --- | --- |
| `machine/local/local.toml` | DNS server and `/etc/hosts` lines |
| `machine/local/home/` | private dotfiles: git identity, SSH hosts |
| `machine/local/ca/*.crt` | CA certificates to trust |
| `machine/local/wallpaper/` | the wallpaper |
| `machine/local/drivers/` | XPPen driver archive (`XPPenLinux*.tar.gz`) |

To start from scratch: `cp -r machine/local.example machine/local` and edit it. SSH private keys
are never stored here, not even in `machine/local/`.

## Not covered

- Logins and app data: browsers, Steam games and shortcuts, Obsidian, Anki, KWallet.
- `git` over `gh`: run `gh auth login` once.
