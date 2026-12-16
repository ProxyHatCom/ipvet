# AGENTS.md — ipvet

**What it does:** CLI that checks IP reputation before you route traffic through it: 12 DNSBLs, datacenter/residential/mobile classification, 0-100 score with letter grade. Standalone, no ProxyHat API needed. Python >= 3.10.

## Install / run
```bash
pipx install ipvet            # fallback: pipx install git+https://github.com/ProxyHatCom/ipvet.git
ipvet check -i 1.2.3.4 -d     # -d = per-blacklist detail
ipvet check -f ips.txt -o out.json
ipvet check -p socks5://user:pass@host:1080   # resolves the exit IP through the proxy, then checks it
ipvet run                     # interactive: paste IPs, blank line starts
```
`python -m ipvet` works too.

## Develop
```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
python -m pytest -q           # offline, no network needed
python -m build               # sdist + wheel
```

## Traps
- Tests must stay offline: mock DNS/HTTP, never hit real DNSBLs or geo services.
- `--proxy` with a ProxyHat gateway: sticky `-sid-` saturates at ~4-5 parallel tunnels, use a unique sid per worker. A city target needs a region (`-region-` before `-city-`).
- DNSBL lookups can be rate-limited or return false hits via public resolvers; a single listing is a signal, not proof.
- Version lives in both `pyproject.toml` and `ipvet/__init__.py`; bump both. Release = push tag `vX.Y.Z` (PyPI trusted publishing, no tokens in the repo).
