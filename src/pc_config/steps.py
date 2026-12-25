"""Every step, in the order they run."""

from .apps.apps import app_items, apply_apps
from .audio.audio import apply_audio, audio_items
from .codecs.codecs import apply_codecs
from .display.display import apply_display, display_items
from .dotfiles.dotfiles import apply_dotfiles, dotfile_items
from .editor.editor import apply_editor, editor_items
from .flatpak.flatpak import apply_flatpak, flatpak_items
from .kde.kde import apply_kde, kde_items
from .network.network import apply_network, network_items
from .nvidia.nvidia import apply_nvidia
from .packages.packages import apply_packages, package_items
from .panels.panels import apply_panels
from .repositories.repositories import apply_repositories
from .shared.setup.model.step import Step
from .shell.shell import apply_shell
from .system.system import apply_system, system_items
from .tablet.tablet import apply_tablet

STEPS = (
    Step("system", "Language, keymap and time zone", apply_system, system_items),
    Step("repos", "RPM Fusion, vendor repositories and Flathub", apply_repositories),
    Step("nvidia", "NVIDIA driver, if there is an NVIDIA GPU", apply_nvidia),
    Step("packages", "RPM packages", apply_packages, package_items),
    Step("codecs", "Full FFmpeg and codecs such as H.264", apply_codecs),
    Step("flatpak", "Applications from Flathub", apply_flatpak, flatpak_items),
    Step("apps", "Applications with their own installers", apply_apps, app_items),
    Step("shell", "zsh with Oh My Zsh as login shell", apply_shell),
    Step("dotfiles", "Files of the home folder", apply_dotfiles, dotfile_items),
    Step("kde", "KDE theme, settings and shortcuts", apply_kde, kde_items),
    Step("panels", "One KDE panel per monitor", apply_panels),
    Step(
        "display", "Resolution and position of monitors", apply_display, display_items
    ),
    Step("audio", "Profiles of the sound cards", apply_audio, audio_items),
    Step("network", "Private DNS, hosts, certificates", apply_network, network_items),
    Step("tablet", "XPPen tablet driver", apply_tablet),
    Step("editor", "VSCodium extensions", apply_editor, editor_items),
)
