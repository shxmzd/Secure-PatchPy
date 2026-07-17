from pathlib import Path

p = Path("securepatch/cli.py")
s = p.read_text(encoding="utf-8")

marker = 'if __name__ == "__main__":'

block = '''

@cli.command("triage-llm-full-subset")
def triage_llm_full_subset_command():
    """Run Ollama-based LLM triage on the full-corpus patch evaluation subset."""
    from securepatch.triage_llm_full import triage_full_subset_with_ollama

    summary = triage_full_subset_with_ollama()

    click.echo("Full subset Ollama LLM triage complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")
'''

if "triage-llm-full-subset" in s:
    print("CLI command already exists. No change made.")
elif marker in s:
    s = s.replace(marker, block + "\n\n" + marker)
    p.write_text(s, encoding="utf-8")
    print("CLI command inserted.")
else:
    print('Could not find: if __name__ == "__main__":')
    print("Open securepatch/cli.py and show me the bottom part of the file.")