from pathlib import Path

p = Path("securepatch/cli.py")
s = p.read_text(encoding="utf-8")

marker = 'if __name__ == "__main__":'

block = '''

@cli.command("deduplicate-full")
def deduplicate_full_command():
    """Detect exact duplicate files in the full valid generated corpus."""
    from securepatch.deduplicator_full import deduplicate_full_corpus

    summary = deduplicate_full_corpus()

    click.echo("Full corpus deduplication complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")
'''

if "deduplicate-full" in s:
    print("CLI command already exists. No change made.")
elif marker in s:
    s = s.replace(marker, block + "\n\n" + marker)
    p.write_text(s, encoding="utf-8")
    print("CLI command inserted.")
else:
    print('Could not find: if __name__ == "__main__":')
    print("Open securepatch/cli.py and show me the bottom part of the file.")