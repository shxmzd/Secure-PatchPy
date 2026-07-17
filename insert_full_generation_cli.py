from pathlib import Path

p = Path("securepatch/cli.py")
s = p.read_text(encoding="utf-8")

marker = 'if __name__ == "__main__":'

block = '''

@cli.command("generate-full-plan")
def generate_full_plan_command():
    """Create the full 221 x 11 generation plan."""
    from securepatch.generation_planner_full import create_full_generation_plan

    summary = create_full_generation_plan()

    click.echo("Full generation plan created")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")


@cli.command("generate-full-with-ollama")
def generate_full_with_ollama_command():
    """Generate the full corpus using local Ollama."""
    from pathlib import Path
    from securepatch.code_generator_real import generate_real_pilot_with_ollama

    summary = generate_real_pilot_with_ollama(
        plan_path=Path("results/runs/full_generation_plan.jsonl"),
        output_dir=Path("data/generated/full"),
        metadata_path=Path("results/runs/full_generation_metadata.jsonl"),
        raw_dir=Path("results/runs/full_ollama_raw"),
        model="qwen2.5-coder:1.5b",
        overwrite=False,
    )

    click.echo("Full Ollama generation complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")
'''

changed = False

if "generate-full-plan" not in s:
    if marker not in s:
        print('Could not find: if __name__ == "__main__":')
        raise SystemExit(1)

    s = s.replace(marker, block + "\n\n" + marker)
    changed = True

if changed:
    p.write_text(s, encoding="utf-8")
    print("Full generation CLI commands inserted.")
else:
    print("Full generation CLI commands already exist. No change made.")