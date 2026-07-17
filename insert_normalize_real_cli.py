from pathlib import Path

p = Path("securepatch/cli.py")
s = p.read_text(encoding="utf-8")

marker = 'if __name__ == "__main__":'

block = '''

@cli.command("normalize-bandit-real-pilot")
def normalize_bandit_real_pilot_command():
    """Normalize Bandit findings for real pilot outputs."""
    from securepatch.normalizer_real import normalize_bandit_real_pilot

    summary = normalize_bandit_real_pilot()

    click.echo("Real pilot Bandit normalization complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")
'''

if "normalize-bandit-real-pilot" in s:
    print("CLI command already exists. No change made.")
elif marker in s:
    s = s.replace(marker, block + "\n\n" + marker)
    p.write_text(s, encoding="utf-8")
    print("CLI command inserted.")
else:
    print('Could not find: if __name__ == "__main__":')
    print("Open securepatch/cli.py and show me the bottom part of the file.")