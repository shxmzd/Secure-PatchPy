from pathlib import Path

p = Path("securepatch/cli.py")
s = p.read_text(encoding="utf-8")

marker = 'if __name__ == "__main__":'

block = '''

@cli.command("generate-real-pilot-report")
def generate_real_pilot_report_command():
    """Generate JSON and HTML reports for the real pilot run."""
    from securepatch.reporter_real import generate_real_pilot_report

    summary = generate_real_pilot_report()

    click.echo("Real pilot report generation complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")
'''

if "generate-real-pilot-report" in s:
    print("CLI command already exists. No change made.")
elif marker in s:
    s = s.replace(marker, block + "\n\n" + marker)
    p.write_text(s, encoding="utf-8")
    print("CLI command inserted.")
else:
    print('Could not find: if __name__ == "__main__":')
    print("Open securepatch/cli.py and show me the bottom part of the file.")