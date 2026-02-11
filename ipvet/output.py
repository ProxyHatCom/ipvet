from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from rich.console import Console
from rich.table import Table

from ipvet.models import IPReport

console = Console()


def _score_style(score: int) -> str:
    if score >= 80:
        return "green"
    if score >= 60:
        return "yellow"
    if score >= 40:
        return "red"
    return "bold red"


def _grade_style(grade: str) -> str:
    if grade == "A":
        return "bold green"
    if grade == "B":
        return "yellow"
    if grade == "C":
        return "red"
    return "bold red"


def _type_style(ip_type: str) -> str:
    if ip_type == "Residential":
        return "green"
    if ip_type == "Mobile":
        return "cyan"
    if ip_type == "Datacenter":
        return "yellow"
    return "red"


def print_report(reports: list[IPReport]) -> None:
    table = Table(title="IP Reputation Report")
    table.add_column("IP", style="cyan", no_wrap=True)
    table.add_column("Type", no_wrap=True)
    table.add_column("ISP", no_wrap=True)
    table.add_column("Country", no_wrap=True)
    table.add_column("Blacklists", justify="right", no_wrap=True)
    table.add_column("Score", justify="right", no_wrap=True)
    table.add_column("Grade", justify="center", no_wrap=True)

    for r in reports:
        if r.error:
            table.add_row(r.ip, "--", "--", "--", "--", "--", f"[red]{r.error}[/red]")
            continue

        bl_text = f"{r.listed_count}/{r.total_checked}"
        if r.listed_count > 0:
            bl_text = f"[red]{bl_text}[/red]"
        else:
            bl_text = f"[green]{bl_text}[/green]"

        table.add_row(
            r.ip,
            f"[{_type_style(r.ip_type)}]{r.ip_type}[/{_type_style(r.ip_type)}]",
            r.info.isp[:30] if r.info.isp else "--",
            r.info.country_code or "--",
            bl_text,
            f"[{_score_style(r.score)}]{r.score}[/{_score_style(r.score)}]",
            f"[{_grade_style(r.grade)}]{r.grade}[/{_grade_style(r.grade)}]",
        )

    console.print(table)


def print_detail(report: IPReport) -> None:
    if report.error:
        return

    listed = [h for h in report.blacklist_hits if h.listed]
    if listed:
        names = ", ".join(h.name for h in listed)
        console.print(f"\n[dim]{report.ip} listed on:[/dim] [red]{names}[/red]")

    clean = [h for h in report.blacklist_hits if not h.listed]
    if clean:
        names = ", ".join(h.name for h in clean)
        console.print(f"[dim]{report.ip} clean on:[/dim] [green]{names}[/green]")


def print_summary(reports: list[IPReport]) -> None:
    total = len(reports)
    clean = sum(1 for r in reports if r.listed_count == 0 and not r.error)
    flagged = sum(1 for r in reports if r.listed_count > 0)
    errors = sum(1 for r in reports if r.error)

    dc = sum(1 for r in reports if r.ip_type == "Datacenter")
    res = sum(1 for r in reports if r.ip_type == "Residential")
    mob = sum(1 for r in reports if r.ip_type == "Mobile")

    avg_score = (
        sum(r.score for r in reports if not r.error) // max(total - errors, 1)
    )

    console.print(f"\n[bold]Summary:[/bold] {total} IPs checked")
    console.print(
        f"  Clean: [green]{clean}[/green]  "
        f"Flagged: [red]{flagged}[/red]  "
        f"Errors: {errors}"
    )
    console.print(
        f"  Residential: [green]{res}[/green]  "
        f"Datacenter: [yellow]{dc}[/yellow]  "
        f"Mobile: [cyan]{mob}[/cyan]"
    )
    console.print(f"  Average score: [{_score_style(avg_score)}]{avg_score}/100[/{_score_style(avg_score)}]")


def export_json(path: str, data: Any) -> None:
    Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")
    console.print(f"\nResults exported to [bold]{path}[/bold]")
