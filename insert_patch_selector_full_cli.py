from pathlib import Path

p = Path("securepatch/cli.py")
s = p.read_text(encoding="utf-8")

marker = 'if __name__ == "__main__":'

block = '''

@cli.command("select-full-patch-candidates")
def select_full_patch_candidates_command():
    """Select full-corpus patch candidates from LLM triage results."""
    from securepatch.patch_selector_full import select_full_patch_candidates

    summary = select_full_patch_candidates()

    click.echo("Full corpus patch candidate selection complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")
'''

if "select-full-patch-candidates" in s:
    print("CLI command already exists. No change made.")
elif marker in s:
    s = s.replace(marker, block + "\n\n" + marker)
    p.write_text(s, encoding="utf-8")
    print("CLI command inserted.")
else:
    print('Could not find: if __name__ == "__main__":')
    print("Open securepatch/cli.py and show me the bottom part of the file.")