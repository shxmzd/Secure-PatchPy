from pathlib import Path

p = Path("securepatch/cli.py")
s = p.read_text(encoding="utf-8")

marker = 'if __name__ == "__main__":'

block = '''

@cli.command("normalize-bandit-full")
def normalize_bandit_full_command():
    """Normalize Bandit findings for the full generated corpus."""
    from securepatch.normalizer_full import normalize_bandit_full_corpus

    summary = normalize_bandit_full_corpus()

    click.echo("Full corpus Bandit normalization complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")
'''

if "normalize-bandit-full" in s:
    print("CLI command already exists. No change made.")
elif marker in s:
    s = s.replace(marker, block + "\n\n" + marker)
    p.write_text(s, encoding="utf-8")
    print("CLI command inserted.")
else:
    print('Could not find: if __name__ == "__main__":')
    print("Open securepatch/cli.py and show me the bottom part of the file.")