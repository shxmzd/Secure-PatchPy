from pathlib import Path

p = Path("securepatch/cli.py")
s = p.read_text(encoding="utf-8")

marker = 'if __name__ == "__main__":'

block = '''

@cli.command("triage-llm-real-pilot")
def triage_llm_real_pilot_command():
    """Run Ollama-based LLM triage for real pilot findings."""
    from securepatch.triage_llm_real import triage_real_pilot_with_ollama

    summary = triage_real_pilot_with_ollama()

    click.echo("Real pilot Ollama LLM triage complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")
'''

if "triage-llm-real-pilot" in s:
    print("CLI command already exists. No change made.")
elif marker in s:
    s = s.replace(marker, block + "\n\n" + marker)
    p.write_text(s, encoding="utf-8")
    print("CLI command inserted.")
else:
    print('Could not find: if __name__ == "__main__":')
    print("Open securepatch/cli.py and show me the bottom part of the file.")