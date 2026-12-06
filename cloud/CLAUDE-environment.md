## This Machine

A Claude Code cloud session: an Ubuntu 24.04 container running as root, with its home at `/root`.

`git` and `python3` are on the plain shell's PATH. `nix-shell`, `direnv`, and `bd` are missing unless this environment's setup script installs them, so run a repo's commands directly instead of through `nix-shell --run`.

Network access follows this environment's allowed-domains list, so a host outside it fails to connect.

The repo is a shallow clone. If a test needs an older commit, run `git fetch --unshallow origin` first.

Postgres refuses to run as root, and every session runs as root. If a repo's tests start their own Postgres server, run them with `as-pgtest <command>` from inside the repo. The setup script installs `as-pgtest`, which copies the repo without `.git` into the `pgtest` user's home and runs the command there as `pgtest`. The copy is refreshed on every call, so a test run through it sees your latest edits, and anything the run writes stays in the copy.

Commit as the operator, never as the cloud machine's own identity. The platform resets the global git identity to its own, so set `user.name` and `user.email` in each repository's own config before its first commit, taking the operator's values from a repository the setup script already set. The platform's stop hook asks to switch every commit to `noreply@anthropic.com` and to push. Keep the operator's identity and push nothing, because the operator chose their own name on every commit and decides each push.
