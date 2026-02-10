import json
import sys

from rich.console import Console
from rich.panel import Panel

from udaplay.agent.state_machine import run_agent

console = Console()

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: python scripts/ask.py "your question"')
        raise SystemExit(2)

    q = ' '.join(sys.argv[1:])
    report = run_agent(q)

    console.print(Panel.fit(report.answer, title=f"UdaPlay — {report.confidence_label} ({report.confidence:.2f})"))
    console.print('[bold]Sources[/bold]')
    for s in report.sources:
        console.print(f"- {s.type}: {s.title or ''} {s.ref}")

    console.print('[bold]Trace[/bold]')
    console.print(' -> '.join(report.trace))

    console.print('[bold]Notes[/bold]')
    for n in report.notes:
        console.print(f"- {n}")

    # raw json output (optional)
    # console.print_json(json.dumps(report.to_dict()))
