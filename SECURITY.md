# Security

## Reporting

Open a private GitHub security advisory on [stavT/claude-themes](https://github.com/stavT/claude-themes) or email the address on the maintainer profile. Please do not file a public issue for an unfixed vulnerability.

## What this project will not do

- It does not read `~/.claude` or `~/.cursor` except the files it is asked to merge, and tests use a temporary home.
- It does not enable persona unless you run `themes persona enable`.
- It does not install third-party plugins. `themes install` may print a plugin command from another project. Do not run that command.
- `scripts/install.sh` installs this repository only, with `uv` or `pipx`, then runs `themes install`. Read the script before piping it to a shell. It refuses to run as root.

## Backups

The first edit of a settings file is copied to the same path plus `.themes-bak`. Each later edit also writes a timestamped `.themes-bak.YYYYMMDDTHHMMSSZ` copy. `themes uninstall` restores the first backup when it exists.
