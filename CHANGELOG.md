<!-- markdownlint-disable MD024 -->

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.1/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.1] - 2026-12-03

### Added

- Unit written by `bw install-units` loads the encrypted systemd credential `baldwin-ssh-key` when
  the credential exists, and `bw auto-commit` pushes over SSH with `baldwin-ssh-key`.

## [0.2.0] - 2026-12-03

### Added

- `bw auto-commit` pushes `HEAD` to each remote listed in the new `push_remotes` configuration key.
  A failed push is retried 3 times with exponential back-off. If any push still fails, the command
  exits with code 1.

### Changed

- `hgit` is not built as a separate AppImage. `hgit` is a shortcut for `bw git`.
- AppImage icon is converted to PNG, and `.DirIcon` and application directory permissions are
  repaired before packaging.

### Fixed

- A `[baldwin]` configuration table without `prettier_config` no longer makes `bw format` pass
  `None` as the Prettier configuration path.

### Removed

- Support for Python 3.10. Python 3.11 or later is now required.

## [0.1.0] - 2026-04-17

### Added

- The `baldwin` package now declares `__all__` for explicit public exports.
- Flatpak-related CI and a Flathub-oriented manifest for downstream packaging.

### Changed

- `bw format` and `bw auto-commit` now run Prettier invocations and filesystem checks
  concurrently, bounded by the number of available CPUs, significantly reducing wall-clock time
  on repositories with many files.
- `-d`/`--debug` moved from the `bw` group to each subcommand (including `hgit`). Invocations
  like `bw -d auto-commit` must now be written as `bw auto-commit -d`.

### Fixed

- Snap app command now uses `bin/bw`, matching the console script installed by the part.

## [0.0.10]

### Changed

- Updated upper bound of Python version requirement.
- Updated all dependencies.
- Use trusted publishing.

## [0.0.9]

### Fixed

- auto-commit: do not try to add files that cannot be opened.

[unreleased]: https://github.com/Tatsh/baldwin/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Tatsh/baldwin/compare/v0.0.10...v0.1.0
[0.0.10]: https://github.com/Tatsh/baldwin/compare/v0.0.9...v0.0.10
[0.0.9]: https://github.com/Tatsh/baldwin/compare/v0.0.8...v0.0.9
