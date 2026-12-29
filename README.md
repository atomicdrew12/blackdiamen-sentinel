# 💎 Black Diamen Sentinel

A small Python tool that watches your Mac's network connections, shows which program opened each one, and raises an alert when something looks suspicious. It's themed after **Black Diamen**, my comic book hero.

```
     /\
    /  \     BLACK DIAMEN SENTINEL
   /    \    Network watch for your Mac
   \    /
    \  /
     \/
```

## Alert levels

| Level | Meaning |
| --- | --- |
| SHIELD HOLDING | Normal: web traffic on ports 80/443, the Mac talking to itself, or a service listening only on this Mac |
| CRACK DETECTED | Worth a second look: a service listening to the whole network, or a connection to a port like 21 (FTP), 23 (Telnet), 3389 (RDP), 5900 (VNC) or 9001/9030 (Tor relays) |
| BREACH | A connection to a classic backdoor or botnet port: 1337, 4444, 5555, 6667 or 31337 |

## How it works

1. Runs `lsof -i -P -n`, the built-in macOS command that lists open network connections.
2. Parses each row into program, process ID, protocol, address and state.
3. Rates each live connection with the rules above.

## Usage

One-time scan, which prints anything that isn't SHIELD HOLDING plus a scoreboard:

```
python3 sentinel.py
```

Watch mode, which checks every 5 seconds and alerts only on new CRACK DETECTED or BREACH connections:

```
python3 sentinel.py --watch
python3 sentinel.py --watch --every 10
```

Press `control` + `C` to stop watch mode.

Requirements: macOS (or Linux with `lsof`) and Python 3. No extra packages.

## Limits

These are simple rules, not proof of an attack. A port number alone doesn't prove a connection is bad, and real malware can use normal ports like 443. Treat alerts as clues to investigate.

## What I learned

- Reading live system data from Python with `subprocess`
- Parsing command output into dictionaries
- Writing detection rules and tuning them to avoid alert fatigue (the first watch mode flagged every normal web connection)
- Building a command-line tool with `argparse`

## Roadmap

- [ ] Unit tests and GitHub Actions
- [ ] Allow-list of known programs
- [ ] Save alerts to a log file

## License

MIT
