import argparse
import subprocess
import time

BANNER = r"""
     /\
    /  \     BLACK DIAMEN SENTINEL
   /    \    Network watch for your Mac
   \    /
    \  /
     \/
"""

# Ports classic backdoors and botnets like to use
BREACH_PORTS = {"1337", "4444", "5555", "6667", "31337"}
# Ports worth a second look when they reach the internet
CRACK_PORTS = {"21", "23", "3389", "5900", "9001", "9030"}


def read_lsof():
    result = subprocess.run(["lsof", "-i", "-P", "-n"], capture_output=True, text=True)
    return result.stdout


def parse_connections(text):
    connections = []
    for line in text.splitlines()[1:]:
        parts = line.split(None, 8)
        if len(parts) < 9:
            continue
        address = parts[8]
        state = ""
        if " (" in address:
            address, state = address.rsplit(" (", 1)
            state = state.rstrip(")")
        connections.append({
            "program": parts[0],
            "pid": parts[1],
            "protocol": parts[7],
            "address": address,
            "state": state,
        })
    return connections


def rate(c):
    if c["state"] == "LISTEN":
        if c["address"].startswith("*:") or c["address"].startswith("0.0.0.0:"):
            return "CRACK DETECTED", "listening to the whole network"
        return "SHIELD HOLDING", "listening on this Mac only"
    if "->" not in c["address"]:
        return None, ""
    remote = c["address"].split("->")[1]
    remote_ip, remote_port = remote.rsplit(":", 1)
    if remote_ip.startswith("127.") or remote_ip == "[::1]":
        return "SHIELD HOLDING", "Mac talking to itself"
    if remote_port in BREACH_PORTS:
        return "BREACH", "port " + remote_port + " is a classic backdoor port"
    if remote_port in CRACK_PORTS:
        return "CRACK DETECTED", "port " + remote_port + " deserves a second look"
    return "SHIELD HOLDING", "normal web traffic" if remote_port in ("443", "80") else "port " + remote_port


def scan(connections):
    totals = {"SHIELD HOLDING": 0, "CRACK DETECTED": 0, "BREACH": 0}
    for c in connections:
        if c["state"] not in ("ESTABLISHED", "LISTEN"):
            continue
        level, reason = rate(c)
        if level is None:
            continue
        totals[level] += 1
        if level != "SHIELD HOLDING":
            print(level, "|", c["program"], "| pid:", c["pid"], "|", c["address"], "|", reason)
    print()
    for level, count in totals.items():
        print(level + ":", count)


def watch(seconds):
    print("Watching for new connections every", seconds, "seconds. Press control+C to stop.")
    seen = set()
    for c in parse_connections(read_lsof()):
        seen.add((c["program"], c["address"]))
    while True:
        time.sleep(seconds)
        for c in parse_connections(read_lsof()):
            key = (c["program"], c["address"])
            if key in seen:
                continue
            seen.add(key)
            level, reason = rate(c)
            if level and level != "SHIELD HOLDING":
                stamp = time.strftime("%H:%M:%S")
                print(stamp, "| NEW |", level, "|", c["program"], "|", c["address"], "|", reason)


def main():
    parser = argparse.ArgumentParser(description="Black Diamen Sentinel: watch your Mac's network connections.")
    parser.add_argument("--watch", action="store_true", help="keep running and alert on new connections")
    parser.add_argument("--every", type=int, default=5, help="seconds between checks in watch mode (default 5)")
    args = parser.parse_args()

    print(BANNER)
    if args.watch:
        try:
            watch(args.every)
        except KeyboardInterrupt:
            print()
            print("Sentinel standing down.")
    else:
        scan(parse_connections(read_lsof()))


if __name__ == "__main__":
    main()
