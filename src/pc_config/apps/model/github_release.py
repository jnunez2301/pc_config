"""The part of a GitHub release that is used."""

from typing import TypedDict


class GithubAsset(TypedDict):
    """A file of a release."""

    name: str
    browser_download_url: str


class GithubRelease(TypedDict):
    """A release and its files."""

    assets: list[GithubAsset]
