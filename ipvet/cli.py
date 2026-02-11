from __future__ import annotations

import asyncio
import re
import sys

import click

from ipvet.checker import check_ip, check_ips
from ipvet.output import (
    console,
    export_json,
    print_detail,
    print_report,
    print_summary,
)
from ipvet.resolver import resolve_exit_ip, resolve_to_ip


def _run(coro):
    return asyncio.run(coro)


def _read_ips_from_file(path: str) -> list[str]:
    lines = open(path, encoding="utf-8").read().strip().splitlines()
    ips = []
    for line in lines:
        line = line.strip()
        if line and not line.startswith("#"):
            ips.append(line)
    return ips


def _is_ip(value: str) -> bool:
    return bool(re.match(r"^\d{1,3}(\.\d{1,3}){3}$", value.strip()))


@click.group(invoke_without_command=True)
@click.version_option(package_name="ipvet")
@click.pass_context
def main(ctx):
    """ipvet -- Check proxy IP reputation before you burn requests."""
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@main.command()
@click.option("--ip", "-i", multiple=True, help="IP address or proxy string to check.")
@click.option("--proxy", "-p", multiple=True, help="SOCKS5 proxy — connects through it to find the exit IP.")
@click.option("--file", "-f", type=click.Path(exists=True), help="File with IPs (one per line).")
@click.option("--timeout", default=15.0, show_default=True, help="Request timeout in seconds.")
@click.option("--detail", "-d", is_flag=True, help="Show per-IP blacklist detail.")
@click.option("--output", "-o", type=click.Path(), help="Export results to JSON.")
def check(ip, proxy, file, timeout, detail, output):
    """Check IP reputation against blacklists and geo databases."""
    targets: list[str] = []

    # Resolve exit IPs through SOCKS5 proxies
    for raw in proxy:
        console.print(f"[dim]Connecting through proxy to discover exit IP...[/dim]")
        try:
            exit_ip = _run(resolve_exit_ip(raw, timeout))
            console.print(f"  [green]Exit IP:[/green] {exit_ip}")
            targets.append(exit_ip)
        except ValueError as e:
            console.print(f"[red]{e}[/red]")
            raise SystemExit(1)

    for raw in ip:
        try:
            targets.append(resolve_to_ip(raw))
        except ValueError as e:
            console.print(f"[red]{e}[/red]")
            raise SystemExit(1)

    if file:
        for line in _read_ips_from_file(file):
            try:
                targets.append(resolve_to_ip(line))
            except ValueError as e:
                console.print(f"[red]{e}[/red]")
                raise SystemExit(1)

    if not targets:
        console.print("[red]No IPs specified. Use --ip, --proxy, or --file.[/red]")
        raise SystemExit(1)

    # Deduplicate while preserving order
    seen = set()
    unique: list[str] = []
    for t in targets:
        if t not in seen:
            seen.add(t)
            unique.append(t)
    targets = unique

    console.print(f"\n[dim]Checking {len(targets)} IP(s) against {12} blacklists...[/dim]\n")

    if len(targets) == 1:
        results = [_run(check_ip(targets[0], timeout))]
    else:
        results = _run(check_ips(targets, timeout))

    print_report(results)

    if detail:
        for r in results:
            print_detail(r)

    if len(results) > 1:
        print_summary(results)

    console.print()

    if output:
        export_json(output, [r.to_dict() for r in results])


@main.command()
@click.option("--timeout", default=10.0, show_default=True, help="Request timeout in seconds.")
@click.option("--detail", "-d", is_flag=True, help="Show per-IP blacklist detail.")
@click.option("--output", "-o", type=click.Path(), help="Export results to JSON.")
def run(timeout, detail, output):
    """Interactive mode -- paste IPs or proxy strings, get reputation reports."""
    console.print("\n[bold]ipvet[/bold] interactive mode\n")
    console.print(
        "[dim]  Paste IPs or SOCKS5 proxy strings (one per line).\n"
        "  Accepted formats:\n"
        "    1.2.3.4\n"
        "    socks5://user:pass@host:port  (connects through proxy)\n"
        "    user:pass@host:port           (connects through proxy)\n"
        "  Enter a blank line when done.[/dim]\n"
    )

    targets: list[str] = []
    while True:
        try:
            line = click.prompt("  IP/Proxy", default="", show_default=False)
        except click.Abort:
            break
        if not line.strip():
            break

        raw = line.strip()
        # If it looks like a proxy string (has @ or socks:// prefix), connect through it
        if "@" in raw or raw.startswith("socks"):
            try:
                console.print(f"  [dim]Connecting through proxy...[/dim]")
                exit_ip = _run(resolve_exit_ip(raw, timeout))
                console.print(f"  [green]Exit IP:[/green] {exit_ip}")
                targets.append(exit_ip)
            except ValueError as e:
                console.print(f"  [red]{e}[/red]")
        else:
            try:
                resolved = resolve_to_ip(raw)
                targets.append(resolved)
                if resolved != raw:
                    console.print(f"  [green]Resolved:[/green] {raw} -> {resolved}")
            except ValueError as e:
                console.print(f"  [red]{e}[/red]")

    if not targets:
        console.print("[red]No IPs provided.[/red]")
        raise SystemExit(1)

    # Deduplicate
    seen = set()
    unique: list[str] = []
    for t in targets:
        if t not in seen:
            seen.add(t)
            unique.append(t)
    targets = unique

    console.print(f"\n[dim]Checking {len(targets)} IP(s) against {12} blacklists...[/dim]\n")

    if len(targets) == 1:
        results = [_run(check_ip(targets[0], timeout))]
    else:
        results = _run(check_ips(targets, timeout))

    print_report(results)

    if detail:
        for r in results:
            print_detail(r)

    if len(results) > 1:
        print_summary(results)

    console.print()

    if output:
        export_json(output, [r.to_dict() for r in results])
