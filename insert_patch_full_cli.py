from pathlib import Path

p = Path("securepatch/cli.py")
s = p.read_text(encoding="utf-8")

marker = 'if __name__ == "__main__":'

block = '''

@cli.command("patch-full-subset")
def patch_full_subset_command():
    """Generate patches for the full-corpus patch evaluation subset using local Ollama."""
    from securepatch.patch_llm_full import generate_full_patches

    summary = generate_full_patches()

    click.echo("Full subset Ollama patch generation complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")
'''

if "patch-full-subset" in s:
    print("CLI command already exists. No change made.")
elif marker in s:
    s = s.replace(marker, block + "\n\n" + marker)
    p.write_text(s, encoding="utf-8")
    print("CLI command inserted.")
else:
    print('Could not find: if __name__ == "__main__":')
    print("Open securepatch/cli.py and show me the bottom part of the file.")