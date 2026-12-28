"""Automatic Alembic migration chaining based on git commit history.

Instead of hardcoding ``down_revision`` in each migration file, this library
determines the revision chain from the order files were committed to git.

Usage in ``script.py.mako``::

    from alembic_git_revisions import get_down_revision

    revision = ${repr(up_revision)}
    down_revision = get_down_revision(revision)

Generate a chain file for environments without git (Docker, CI)::

    alembic-git-revisions /path/to/versions
"""

from __future__ import annotations

import argparse
import pathlib
import sys

from alembic_git_revisions._chain import (
    CHAIN_FILENAME as CHAIN_FILENAME,
)
from alembic_git_revisions._chain import (
    MigrationFile as MigrationFile,
)
from alembic_git_revisions._chain import (
    build_chain as build_chain,
)
from alembic_git_revisions._chain import (
    generate_chain_file as generate_chain_file,
)
from alembic_git_revisions._chain import (
    get_down_revision as get_down_revision,
)
from alembic_git_revisions._chain import (
    parse_versions_dir as parse_versions_dir,
)


def _cli() -> None:
    """CLI entry point: generate revision_chain.json."""
    parser = argparse.ArgumentParser(
        prog="alembic-git-revisions",
        description=(
            "Write revision_chain.json beside the versions directory, from git "
            "history, for environments without git (Docker images, CI)."
        ),
    )
    parser.add_argument(
        "versions_dir",
        metavar="versions-directory",
        type=pathlib.Path,
        help="the Alembic versions directory",
    )
    args = parser.parse_args()

    if not args.versions_dir.is_dir():
        parser.error(f"{args.versions_dir} is not a directory")

    # A missing git or a shallow clone is a problem with the environment,
    # and an unwritable directory an ordinary user error: report them as a
    # message rather than a traceback.
    try:
        generate_chain_file(args.versions_dir)
    except (RuntimeError, OSError) as exc:
        print(f"{parser.prog}: error: {exc}", file=sys.stderr)  # noqa: T201
        sys.exit(1)
