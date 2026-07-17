from pathlib import Path

p = Path("securepatch/cli.py")
s = p.read_text(encoding="utf-8")

marker = 'if __name__ == "__main__":'

block = '''

@cli.command("deduplicate-real-pilot")
def deduplicate_real_pilot_command():
    """Detect exact duplicate real pilot generated Python files."""
    from securepatch.deduplicator_real import deduplicate_real_pilot

    summary = deduplicate_real_pilot()

    click.echo("Real pilot deduplication complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")
'''

if "deduplicate-real-pilot" in s:
    print("CLI command already exists. No change made.")
elif marker in s:
    s = s.replace(marker, block + "\n\n" + marker)
    p.write_text(s, encoding="utf-8")
    print("CLI command inserted.")
else:
    print('Could not find: if __name__ == "__main__":')
    print("Open securepatch/cli.py and show me the bottom part of the file.")