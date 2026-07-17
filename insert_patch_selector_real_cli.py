from pathlib import Path

p = Path("securepatch/cli.py")
s = p.read_text(encoding="utf-8")

marker = 'if __name__ == "__main__":'

block = '''

@cli.command("select-real-pilot-patch-candidates")
def select_real_pilot_patch_candidates_command():
    """Select real pilot findings that should be patched."""
    from securepatch.patch_selector_real import select_real_pilot_patch_candidates

    summary = select_real_pilot_patch_candidates()

    click.echo("Real pilot patch candidate selection complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")
'''

if "select-real-pilot-patch-candidates" in s:
    print("CLI command already exists. No change made.")
elif marker in s:
    s = s.replace(marker, block + "\n\n" + marker)
    p.write_text(s, encoding="utf-8")
    print("CLI command inserted.")
else:
    print('Could not find: if __name__ == "__main__":')
    print("Open securepatch/cli.py and show me the bottom part of the file.")