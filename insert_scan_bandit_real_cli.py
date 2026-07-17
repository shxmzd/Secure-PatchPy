from pathlib import Path

p = Path("securepatch/cli.py")
s = p.read_text(encoding="utf-8")

marker = 'if __name__ == "__main__":'

block = '''

@cli.command("scan-bandit-real-pilot")
def scan_bandit_real_pilot_command():
    """Run Bandit scan on real pilot generated Python files."""
    from securepatch.scanner_bandit_real import scan_bandit_real_pilot

    summary = scan_bandit_real_pilot()

    click.echo("Real pilot Bandit scan complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")
'''

if "scan-bandit-real-pilot" in s:
    print("CLI command already exists. No change made.")
elif marker in s:
    s = s.replace(marker, block + "\n\n" + marker)
    p.write_text(s, encoding="utf-8")
    print("CLI command inserted.")
else:
    print('Could not find: if __name__ == "__main__":')
    print("Open securepatch/cli.py and show me the bottom part of the file.")