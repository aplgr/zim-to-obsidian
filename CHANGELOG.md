# Changelog

All notable changes to this project will be documented in this file.

The format is based on *Keep a Changelog* and the project follows a pragmatic form of semantic versioning.


## [Unreleased]

### Fixed
- Derive the package metadata and CLI version from the same source so `zim2obsidian --version` reports the installed version.

## [0.1.1]

### Fixed
- Convert Windows-style relative attachment and image paths without changing the copied filenames.
- Preserve attachment links with spaces, brackets, and other special characters, including correctly escaped Markdown labels.
- Keep Zim verbatim and fenced code content literal.

### Added
- Convert Zim tags in prose and headings while preserving links, email addresses, URLs, and code.
- Regression tests for inline conversion and a CLI test that verifies links against copied attachments.

## [0.1.0] - 2026-01-17

### Added
- Convert Zim notebook sources (`.txt` pages) to Obsidian-ready Markdown.
- Optional YAML front matter (default) or plain Markdown (`--no-frontmatter`).
- Copy non-page files (attachments) into the destination vault.
- Best-effort conversion for common Zim markup (headings, lists, checkboxes, links, images).
- CLI options:
  - `--overwrite` to overwrite existing destination files
  - `--dry-run` to plan outputs without writing files
  - `--no-frontmatter` to disable YAML front matter
- Anonymized example notebook and pytest-based test suite.
