from pathlib import Path

p = Path("securepatch/cli.py")
s = p.read_text(encoding="utf-8")

marker = 'if __name__ == "__main__":'

block = '''

@cli.command("create-full-review-template")
def create_full_review_template_command():
    """Create a manual review template for full corpus findings."""
    from securepatch.manual_review_full import create_full_review_template

    summary = create_full_review_template()

    click.echo("Full corpus manual review template created")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")
'''

if "create-full-review-template" in s:
    print("CLI command already exists. No change made.")
elif marker in s:
    s = s.replace(marker, block + "\n\n" + marker)
    p.write_text(s, encoding="utf-8")
    print("CLI command inserted.")
else:
    print('Could not find: if __name__ == "__main__":')
    print("Open securepatch/cli.py and show me the bottom part of the file.")