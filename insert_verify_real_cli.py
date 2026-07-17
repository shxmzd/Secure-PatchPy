from pathlib import Path

p = Path("securepatch/cli.py")
s = p.read_text(encoding="utf-8")

marker = 'if __name__ == "__main__":'

block = '''

@cli.command("verify-real-pilot-patches")
def verify_real_pilot_patches_command():
    """Verify real pilot patches with parse-check and Bandit."""
    from securepatch.verifier_real import verify_real_pilot_patches

    summary = verify_real_pilot_patches()

    click.echo("Real pilot patch verification complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")
'''

if "verify-real-pilot-patches" in s:
    print("CLI command already exists. No change made.")
elif marker in s:
    s = s.replace(marker, block + "\n\n" + marker)
    p.write_text(s, encoding="utf-8")
    print("CLI command inserted.")
else:
    print('Could not find: if __name__ == "__main__":')
    print("Open securepatch/cli.py and show me the bottom part of the file.")