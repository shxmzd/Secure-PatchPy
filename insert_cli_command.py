from pathlib import Path

p = Path("securepatch/cli.py")
s = p.read_text(encoding="utf-8")

marker = 'if __name__ == "__main__":'

block = '''

@cli.command("generate-real-pilot-with-ollama")
def generate_real_pilot_with_ollama_command():
    """Generate real pilot Python samples using local Ollama."""
    from securepatch.code_generator_real import generate_real_pilot_with_ollama

    summary = generate_real_pilot_with_ollama()

    click.echo("Real pilot Ollama generation complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")
'''

if "generate-real-pilot-with-ollama" in s:
    print("CLI command already exists. No change made.")
elif marker in s:
    s = s.replace(marker, block + "\n\n" + marker)
    p.write_text(s, encoding="utf-8")
    print("CLI command inserted.")
else:
    print('Could not find: if __name__ == "__main__":')
    print("Open securepatch/cli.py and show me the bottom part of the file.")