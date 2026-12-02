## This Machine

A Claude Code cloud session: an Ubuntu 24.04 container running as root, with its home at `/root`.

`git` and `python3` are on the plain shell's PATH. `nix-shell`, `direnv`, and `bd` are missing unless this environment's setup script installs them, so run a repo's commands directly instead of through `nix-shell --run`.

Network access follows this environment's allowed-domains list, so a host outside it fails to connect.
