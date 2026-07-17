from pathlib import Path

p = Path("securepatch/cli.py")
s = p.read_text(encoding="utf-8")

marker = 'if __name__ == "__main__":'

block = '''

@cli.command("verify-full-patches")
def verify_full_patches_command():
    """Verify full-subset patches with parse-check and Bandit."""
    from securepatch.verifier_full import verify_full_patches

    summary = verify_full_patches()

    click.echo("Full subset patch verification complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")
'''

if "verify-full-patches" in s:
    print("CLI command already exists. No change made.")
elif marker in s:
    s = s.replace(marker, block + "\n\n" + marker)
    p.write_text(s, encoding="utf-8")
    print("CLI command inserted.")
else:
    print('Could not find: if __name__ == "__main__":')
    print("Open securepatch/cli.py and show me the bottom part of the file.")