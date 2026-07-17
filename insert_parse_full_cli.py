from pathlib import Path

p = Path("securepatch/cli.py")
s = p.read_text(encoding="utf-8")

marker = 'if __name__ == "__main__":'

block = '''

@cli.command("parse-check-full")
def parse_check_full_command():
    """Parse-check full generated Python corpus."""
    from securepatch.parser_check_full import parse_check_full_corpus

    summary = parse_check_full_corpus()

    click.echo("Full corpus parse-check complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")
'''

if "parse-check-full" in s:
    print("CLI command already exists. No change made.")
elif marker in s:
    s = s.replace(marker, block + "\n\n" + marker)
    p.write_text(s, encoding="utf-8")
    print("CLI command inserted.")
else:
    print('Could not find: if __name__ == "__main__":')
    print("Open securepatch/cli.py and show me the bottom part of the file.")