from pathlib import Path

p = Path("securepatch/cli.py")
s = p.read_text(encoding="utf-8")

marker = 'if __name__ == "__main__":'

block = '''

@cli.command("summarize-full-metrics")
def summarize_full_metrics_command():
    """Build metrics summary for the full experiment."""
    from securepatch.metrics_full import summarize_full_metrics

    metrics = summarize_full_metrics()

    click.echo("Full metrics summary complete")
    for key, value in metrics.items():
        click.echo(f"{key}: {value}")
'''

if "summarize-full-metrics" in s:
    print("CLI command already exists. No change made.")
elif marker in s:
    s = s.replace(marker, block + "\n\n" + marker)
    p.write_text(s, encoding="utf-8")
    print("CLI command inserted.")
else:
    print('Could not find: if __name__ == "__main__":')
    print("Open securepatch/cli.py and show me the bottom part of the file.")