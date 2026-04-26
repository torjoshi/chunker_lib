"""Histogram rendering for chunk statistics.

Supports three output modes:
- Terminal: rich table with ASCII bar column (no display dependency).
- PNG: matplotlib bar charts saved to a file path (optional dep).
- JSON: raw stats as a JSON-serializable dict for downstream use.
"""

from __future__ import annotations

import dataclasses

from rich.console import Console
from rich.table import Table

from chunking_lib.analysis.stats import LevelStats

_BAR_WIDTH = 20
_BAR_CHAR = "█"


def render_terminal(
    stats: dict[int, LevelStats], console: Console | None = None
) -> None:
    """Render chunk statistics as a rich table in the terminal.

    Displays per-level count, size stats, orphan count, and a proportional
    bar column scaled to the level with the largest mean chunk size.

    Args:
        stats: Mapping from level to LevelStats (output of compute_stats).
        console: Rich Console to write to. Defaults to stdout Console.
    """
    if console is None:
        console = Console()

    if not stats:
        console.print("[yellow]No chunk statistics to display.[/yellow]")
        return

    table = Table(title="Chunk Statistics by Level", show_lines=True)
    table.add_column("Level", justify="right", style="bold")
    table.add_column("Count", justify="right")
    table.add_column("Min", justify="right")
    table.add_column("Max", justify="right")
    table.add_column("Mean", justify="right")
    table.add_column("Std Dev", justify="right")
    table.add_column("Orphans", justify="right")
    table.add_column("Mean size", justify="left")

    max_mean = max(ls.mean_chars for ls in stats.values()) or 1

    for level in sorted(stats.keys()):
        ls = stats[level]
        bar_len = max(1, round(ls.mean_chars / max_mean * _BAR_WIDTH))
        bar = f"[green]{_BAR_CHAR * bar_len}[/green]"
        orphan_style = "red" if ls.orphan_count else ""
        orphan_cell = (
            f"[{orphan_style}]{ls.orphan_count}[/{orphan_style}]"
            if orphan_style
            else str(ls.orphan_count)
        )
        table.add_row(
            str(level),
            str(ls.count),
            str(ls.min_chars),
            str(ls.max_chars),
            f"{ls.mean_chars:.1f}",
            f"{ls.std_dev:.1f}",
            orphan_cell,
            bar,
        )

    console.print(table)


def render_png(stats: dict[int, LevelStats], path: str) -> None:
    """Save chunk statistics as a matplotlib PNG bar chart.

    Renders two side-by-side charts: chunk count per level and mean
    chunk size per level.

    Args:
        path: File path for the output PNG (e.g. "stats.png").
        stats: Mapping from level to LevelStats (output of compute_stats).

    Raises:
        ImportError: If matplotlib is not installed.
    """
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise ImportError(
            "matplotlib is required for PNG export. "
            "Install it with: pip install chunking-lib[matplotlib]"
        ) from exc

    levels = sorted(stats.keys())
    counts = [stats[lv].count for lv in levels]
    means = [stats[lv].mean_chars for lv in levels]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))

    ax1.bar(levels, counts, color="steelblue")
    ax1.set_title("Chunk Count by Level")
    ax1.set_xlabel("Level")
    ax1.set_ylabel("Count")
    ax1.set_xticks(levels)

    ax2.bar(levels, means, color="seagreen")
    ax2.set_title("Mean Chunk Size by Level")
    ax2.set_xlabel("Level")
    ax2.set_ylabel("Characters (mean)")
    ax2.set_xticks(levels)

    plt.tight_layout()
    plt.savefig(path)
    plt.close(fig)


def to_json(stats: dict[int, LevelStats]) -> dict[str, dict]:
    """Convert chunk statistics to a JSON-serializable dictionary.

    Keys are level numbers (as strings). Values contain all LevelStats
    fields. Safe to pass directly to json.dumps().

    Args:
        stats: Mapping from level to LevelStats (output of compute_stats).

    Returns:
        Dict keyed by level string with per-level stat dicts.
    """
    return {str(level): dataclasses.asdict(ls) for level, ls in sorted(stats.items())}
