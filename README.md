
<p align="center">
  <img src="asset/terminalglow-preview.png" alt="terminalGlow Preview" width="100%">
</p>

# terminalGlow

A personalized terminal welcome screen, 3D-style text generator, live system dashboard and Modern Gradient shell prompt.

## Highlights

- Generates a large, uppercase, dimensional block heading from a name.
- Clears previous terminal output before showing the welcome dashboard.
- Cyan, blue, violet and magenta gradient styling.
- System overview: user, host, OS, shell, CPU, RAM, disk, network IP and uptime.
- Live dashboard mode refreshes CPU, memory, disk and network throughput every second.
- Automatic Bash and Zsh profile detection.
- Persistent welcome screen and Modern Gradient command prompt.
- Per-user configuration, so root and regular accounts can be configured independently.
- Safe marker-based updates and uninstall. Existing shell files are backed up before first edit.
- Python 3 standard library only. No pip dependencies.

## Supported systems

Ubuntu, Debian, Kali Linux, Fedora and Arch Linux. Requires Python 3 and Bash or Zsh. Uses `/proc` metrics on Linux; unavailable metrics are shown as unavailable rather than causing a crash.

## Install

Extract the archive, enter the project directory and run:

```bash
bash install.sh
```

The installer places the app in `~/.local/share/terminalglow`, installs the `terminalglow` command in `~/.local/bin`, adds that directory to the detected shell profile when needed, then asks for a display name. For example, enter `Mehdi`. The saved name is uppercased automatically.

Open a new terminal to see the dashboard and prompt.

### Root and regular user

Installation is per account. If you install with `sudo`, it configures root. To configure your normal account, run the installer as that account without `sudo`. Do not use `sudo` unless you specifically want to configure root.

## Menu

```bash
terminalglow
```

1. Generate 3D-style name
2. Live system dashboard
3. Preview welcome screen
4. Install automatic welcome and prompt
5. Uninstall welcome and prompt
6. Change saved display name
0. Exit

## Useful commands

```bash
terminalglow --help
terminalglow --welcome
terminalglow --welcome --name Hassan
terminalglow --monitor
terminalglow --install
terminalglow --uninstall
```

## Startup behaviour

The installer adds a clearly marked block to the detected user's `~/.bashrc` or `~/.zshrc`. It runs only for interactive terminals and clears the screen before displaying the welcome dashboard. A separate marked block sets the Modern Gradient shell prompt.

The prompt customizes shell text only. Terminal emulator settings such as font, window background, padding and tab layout are controlled by the terminal emulator and are not changed by this shell-independent project.

## Uninstall and recovery

Run:

```bash
terminalglow --uninstall
```

This removes only terminalGlow-managed welcome and prompt blocks. It retains the original shell profile, backup and saved name. A one-time backup is stored beside the shell profile as `.bashrc.terminalglow-backup` or `.zshrc.terminalglow-backup`.

## Troubleshooting

- `terminalglow: command not found`: open a new shell or run `export PATH="$HOME/.local/bin:$PATH"`.
- Welcome screen not shown: verify the managed block exists in the current user's `~/.bashrc` or `~/.zshrc`.
- Root and normal user look different: install separately for each account. Each account has its own home directory and configuration.
- Syntax error in shell startup: run `bash -n ~/.bashrc` or `zsh -n ~/.zshrc` for the current account.
- No colours: use a terminal with ANSI/24-bit colour support.

## Tests

Run the test suite with:

```bash
python3 -m unittest discover -s tests -v
```

This is an early-stage utility. It has smoke tests but has not been exhaustively tested on every terminal emulator, shell framework or distribution. No project can guarantee zero errors on every environment.

## License

MIT
