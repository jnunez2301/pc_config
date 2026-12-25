"""The part of a JetBrains release that is used."""

from typing import TypedDict


class JetbrainsDownload(TypedDict):
    """An archive and the file with its checksum."""

    link: str
    checksumLink: str


class JetbrainsDownloads(TypedDict):
    """Archives by platform."""

    linux: JetbrainsDownload


class JetbrainsRelease(TypedDict):
    """A version of a product."""

    version: str
    downloads: JetbrainsDownloads


class PycharmReleases(TypedDict):
    """Latest release of PyCharm."""

    PCP: list[JetbrainsRelease]
