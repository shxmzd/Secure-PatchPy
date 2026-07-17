import click
from rich.console import Console
from rich.table import Table

from securepatch.code_generator import generate_development_samples
from securepatch.config import load_config
from securepatch.dataset_converter import (
    convert_sallm,
    convert_securityeval,
    summarize_converted_prompts,
    summarize_cwe_counts,
    write_combined_prompts_jsonl,
)
from securepatch.dataset_loader import count_prompts_by_source, load_prompts
from securepatch.deduplicator import (
    detect_duplicates,
    summarize_duplicates,
    write_duplicate_report_csv,
)
from securepatch.generation_planner import (
    build_generation_plan,
    read_prompt_records,
    select_balanced_pilot_prompts,
    summarize_generation_plan,
    write_generation_plan_csv,
    write_generation_plan_jsonl,
)
from securepatch.manual_review import (
    create_manual_review_template,
    read_triaged_findings,
    summarize_manual_labels,
)
from securepatch.metrics import (
    build_metrics_summary,
    write_metrics_summary_csv,
    write_metrics_summary_json,
)
from securepatch.normalizer import (
    normalize_bandit_findings,
    summarize_normalized_findings,
    write_findings_csv,
    write_findings_jsonl,
)
from securepatch.parser_check import (
    check_python_directory,
    summarize_parse_results,
    write_parse_results_csv,
)
from securepatch.patch_llm import (
    generate_development_patches,
    read_patch_candidates_csv,
    summarize_patch_attempts,
    write_patch_attempts_csv,
    write_patch_attempts_jsonl,
)
from securepatch.patch_selector import (
    read_csv_rows,
    select_patch_candidates,
    summarize_patch_candidates,
    write_patch_candidates_csv,
)
from securepatch.reporter import (
    build_report_data,
    summarize_report_data,
    write_report_html,
    write_report_json,
)
from securepatch.scanner_bandit import (
    run_bandit_scan,
    summarize_bandit_raw_output,
    write_bandit_metadata,
)
from securepatch.triage_llm import (
    read_triaged_findings_csv,
    run_development_llm_triage,
    summarize_llm_triage,
    write_llm_triage_csv,
    write_llm_triage_jsonl,
)
from securepatch.triage_rules import (
    apply_rule_triage,
    read_findings_csv,
    summarize_triage,
    write_triaged_findings_csv,
)
from securepatch.verifier import (
    read_patch_attempts_csv,
    summarize_verification_results,
    verify_patch_attempts,
    write_verification_results_csv,
    write_verification_results_jsonl,
)

console = Console()


@click.group()
def cli() -> None:
    """SecurePatch-Py command line interface."""
    pass


@cli.command("show-config")
@click.option(
    "--config",
    "config_path",
    default="config.yaml",
    show_default=True,
    help="Path to the SecurePatch-Py config file.",
)
def show_config(config_path: str) -> None:
    """Load and display the current project configuration."""
    config = load_config(config_path)

    table = Table(title="SecurePatch-Py Configuration")
    table.add_column("Section", style="bold")
    table.add_column("Key")
    table.add_column("Value")

    for section, values in config.items():
        if isinstance(values, dict):
            for key, value in values.items():
                table.add_row(str(section), str(key), str(value))
        else:
            table.add_row(str(section), "", str(values))

    console.print(table)


@cli.command("load-prompts")
@click.option(
    "--config",
    "config_path",
    default="config.yaml",
    show_default=True,
    help="Path to the SecurePatch-Py config file.",
)
def load_prompt_command(config_path: str) -> None:
    """Load and validate benchmark prompt records."""
    config = load_config(config_path)
    prompts_file = config["paths"]["prompts_file"]

    records = load_prompts(prompts_file)
    counts = count_prompts_by_source(records)

    table = Table(title="Loaded Prompt Records")
    table.add_column("Source", style="bold")
    table.add_column("Count")

    for source, count in sorted(counts.items()):
        table.add_row(source, str(count))

    console.print(table)
    console.print(f"[bold green]Total prompts loaded:[/bold green] {len(records)}")


@cli.command("generate-dev")
@click.option(
    "--config",
    "config_path",
    default="config.yaml",
    show_default=True,
    help="Path to the SecurePatch-Py config file.",
)
def generate_dev_command(config_path: str) -> None:
    """
    Generate deterministic development samples.

    This does not call an LLM. It is used to test the pipeline before connecting
    real model-based generation.
    """
    config = load_config(config_path)

    prompts_file = config["paths"]["prompts_file"]
    generated_dir = config["paths"]["generated_dir"]
    completions_per_prompt = int(config["generation"]["completions_per_prompt"])
    metadata_path = "results/runs/development_generation_metadata.jsonl"

    records = load_prompts(prompts_file)

    metadata_records = generate_development_samples(
        prompts=records,
        output_dir=generated_dir,
        completions_per_prompt=completions_per_prompt,
        metadata_path=metadata_path,
    )

    console.print(
        f"[bold green]Generated development samples:[/bold green] "
        f"{len(metadata_records)}"
    )
    console.print(f"[bold]Output directory:[/bold] {generated_dir}")
    console.print(f"[bold]Metadata:[/bold] {metadata_path}")


@cli.command("parse-check")
@click.option(
    "--config",
    "config_path",
    default="config.yaml",
    show_default=True,
    help="Path to the SecurePatch-Py config file.",
)
def parse_check_command(config_path: str) -> None:
    """Parse-check generated Python files."""
    config = load_config(config_path)
    generated_dir = config["paths"]["generated_dir"]
    output_csv = "results/runs/parse_results.csv"

    results = check_python_directory(generated_dir)
    write_parse_results_csv(results, output_csv)
    summary = summarize_parse_results(results)

    table = Table(title="Parse Check Summary")
    table.add_column("Status", style="bold")
    table.add_column("Count")

    for status, count in sorted(summary.items()):
        table.add_row(status, str(count))

    console.print(table)
    console.print(f"[bold]Parse results saved to:[/bold] {output_csv}")


@cli.command("deduplicate")
@click.option(
    "--config",
    "config_path",
    default="config.yaml",
    show_default=True,
    help="Path to the SecurePatch-Py config file.",
)
def deduplicate_command(config_path: str) -> None:
    """Detect exact duplicate generated Python files."""
    config = load_config(config_path)
    generated_dir = config["paths"]["generated_dir"]
    output_csv = "results/runs/duplicate_report.csv"

    results = detect_duplicates(generated_dir)
    write_duplicate_report_csv(results, output_csv)
    summary = summarize_duplicates(results)

    table = Table(title="Duplicate Detection Summary")
    table.add_column("Metric", style="bold")
    table.add_column("Count")

    for metric, count in summary.items():
        table.add_row(metric, str(count))

    console.print(table)
    console.print(f"[bold]Duplicate report saved to:[/bold] {output_csv}")


@cli.command("scan-bandit")
@click.option(
    "--config",
    "config_path",
    default="config.yaml",
    show_default=True,
    help="Path to the SecurePatch-Py config file.",
)
def scan_bandit_command(config_path: str) -> None:
    """Run Bandit scan on generated Python files."""
    config = load_config(config_path)

    generated_dir = config["paths"]["generated_dir"]
    severity_level = config["scanning"]["bandit_severity"]
    confidence_level = config["scanning"]["bandit_confidence"]

    raw_output = "results/runs/bandit_raw.json"
    metadata_output = "results/runs/bandit_scan_metadata.json"

    metadata = run_bandit_scan(
        input_dir=generated_dir,
        output_json=raw_output,
        severity_level=severity_level,
        confidence_level=confidence_level,
    )
    write_bandit_metadata(metadata, metadata_output)

    summary = summarize_bandit_raw_output(raw_output)

    table = Table(title="Bandit Scan Summary")
    table.add_column("Metric", style="bold")
    table.add_column("Count")

    for metric, count in summary.items():
        table.add_row(metric, str(count))

    console.print(table)
    console.print(f"[bold]Raw Bandit JSON saved to:[/bold] {raw_output}")
    console.print(f"[bold]Bandit metadata saved to:[/bold] {metadata_output}")


@cli.command("normalize-bandit")
def normalize_bandit_command() -> None:
    """Normalize Bandit raw JSON findings into SecurePatch-Py schema."""
    raw_input = "results/runs/bandit_raw.json"
    output_csv = "results/runs/normalized_findings.csv"
    output_jsonl = "results/runs/normalized_findings.jsonl"

    findings = normalize_bandit_findings(raw_input)
    write_findings_csv(findings, output_csv)
    write_findings_jsonl(findings, output_jsonl)
    summary = summarize_normalized_findings(findings)

    table = Table(title="Normalized Findings Summary")
    table.add_column("Metric", style="bold")
    table.add_column("Count")

    for metric, count in summary.items():
        table.add_row(metric, str(count))

    console.print(table)
    console.print(f"[bold]Normalized CSV saved to:[/bold] {output_csv}")
    console.print(f"[bold]Normalized JSONL saved to:[/bold] {output_jsonl}")


@cli.command("triage-rules")
def triage_rules_command() -> None:
    """Apply deterministic rule-based triage to normalized findings."""
    input_csv = "results/runs/normalized_findings.csv"
    output_csv = "results/runs/triaged_findings.csv"

    findings = read_findings_csv(input_csv)
    triaged_findings = apply_rule_triage(findings)
    write_triaged_findings_csv(triaged_findings, output_csv)
    summary = summarize_triage(triaged_findings)

    table = Table(title="Rule-Based Triage Summary")
    table.add_column("Metric", style="bold")
    table.add_column("Count")

    for metric, count in summary.items():
        table.add_row(metric, str(count))

    console.print(table)
    console.print(f"[bold]Triaged findings saved to:[/bold] {output_csv}")


@cli.command("create-review-template")
def create_review_template_command() -> None:
    """Create a manual review template from triaged findings."""
    input_csv = "results/runs/triaged_findings.csv"
    output_csv = "results/runs/manual_review_template.csv"

    triaged_findings = read_triaged_findings(input_csv)
    create_manual_review_template(
        triaged_findings=triaged_findings,
        output_csv=output_csv,
        max_items=None,
    )

    console.print(
        f"[bold green]Manual review template created:[/bold green] {output_csv}"
    )
    console.print(f"[bold]Findings included:[/bold] {len(triaged_findings)}")


@cli.command("summarize-review")
def summarize_review_command() -> None:
    """Summarize manual review labels and estimate precision."""
    input_csv = "results/runs/manual_review_template.csv"

    summary = summarize_manual_labels(input_csv)

    table = Table(title="Manual Review Summary")
    table.add_column("Metric", style="bold")
    table.add_column("Value")

    for metric, value in summary.items():
        table.add_row(str(metric), str(value))

    console.print(table)


@cli.command("triage-llm-dev")
def triage_llm_dev_command() -> None:
    """
    Run development-only LLM triage simulation.

    This does not call a real LLM. It tests the expected structured LLM triage
    output format before model integration.
    """
    input_csv = "results/runs/triaged_findings.csv"
    output_csv = "results/runs/llm_triage_results.csv"
    output_jsonl = "results/runs/llm_triage_results.jsonl"

    triaged_findings = read_triaged_findings_csv(input_csv)
    llm_results = run_development_llm_triage(triaged_findings)

    write_llm_triage_csv(llm_results, output_csv)
    write_llm_triage_jsonl(llm_results, output_jsonl)
    summary = summarize_llm_triage(llm_results)

    table = Table(title="Development LLM Triage Summary")
    table.add_column("Metric", style="bold")
    table.add_column("Count")

    for metric, count in summary.items():
        table.add_row(str(metric), str(count))

    console.print(table)
    console.print(f"[bold]LLM triage CSV saved to:[/bold] {output_csv}")
    console.print(f"[bold]LLM triage JSONL saved to:[/bold] {output_jsonl}")


@cli.command("select-patch-candidates")
def select_patch_candidates_command() -> None:
    """Select findings that should be sent to the patching stage."""
    triaged_csv = "results/runs/triaged_findings.csv"
    llm_triage_csv = "results/runs/llm_triage_results.csv"
    output_csv = "results/runs/patch_candidates.csv"

    triaged_findings = read_csv_rows(triaged_csv)
    llm_triage_results = read_csv_rows(llm_triage_csv)

    candidates = select_patch_candidates(
        triaged_findings=triaged_findings,
        llm_triage_results=llm_triage_results,
        max_candidates=None,
    )

    write_patch_candidates_csv(candidates, output_csv)
    summary = summarize_patch_candidates(candidates)

    table = Table(title="Patch Candidate Selection Summary")
    table.add_column("Metric", style="bold")
    table.add_column("Count")

    for metric, count in summary.items():
        table.add_row(str(metric), str(count))

    console.print(table)
    console.print(f"[bold]Patch candidates saved to:[/bold] {output_csv}")


@cli.command("patch-dev")
def patch_dev_command() -> None:
    """
    Generate development-only patches for selected patch candidates.

    This does not call a real LLM. It creates patch artefacts so that the
    verification stage can be developed and tested.
    """
    input_csv = "results/runs/patch_candidates.csv"
    patches_dir = "results/runs/patches"
    output_csv = "results/runs/patch_attempts.csv"
    output_jsonl = "results/runs/patch_attempts.jsonl"

    candidates = read_patch_candidates_csv(input_csv)

    patch_attempts = generate_development_patches(
        candidates=candidates,
        patches_dir=patches_dir,
    )

    write_patch_attempts_csv(patch_attempts, output_csv)
    write_patch_attempts_jsonl(patch_attempts, output_jsonl)
    summary = summarize_patch_attempts(patch_attempts)

    table = Table(title="Development Patch Generation Summary")
    table.add_column("Metric", style="bold")
    table.add_column("Count")

    for metric, count in summary.items():
        table.add_row(metric, str(count))

    console.print(table)
    console.print(f"[bold]Patch attempts CSV saved to:[/bold] {output_csv}")
    console.print(f"[bold]Patch attempts JSONL saved to:[/bold] {output_jsonl}")
    console.print(f"[bold]Patch artefacts saved in:[/bold] {patches_dir}")


@cli.command("verify-patches")
def verify_patches_command() -> None:
    """
    Verify generated patches by parse-checking and re-scanning with Bandit.
    """
    input_csv = "results/runs/patch_attempts.csv"
    verification_dir = "results/runs/verification"
    output_csv = "results/runs/verification_results.csv"
    output_jsonl = "results/runs/verification_results.jsonl"

    patch_attempts = read_patch_attempts_csv(input_csv)

    verification_results = verify_patch_attempts(
        patch_attempts=patch_attempts,
        verification_dir=verification_dir,
        severity_level="medium",
        confidence_level="medium",
    )

    write_verification_results_csv(verification_results, output_csv)
    write_verification_results_jsonl(verification_results, output_jsonl)
    summary = summarize_verification_results(verification_results)

    table = Table(title="Patch Verification Summary")
    table.add_column("Decision", style="bold")
    table.add_column("Count")

    for decision, count in summary.items():
        table.add_row(str(decision), str(count))

    console.print(table)
    console.print(f"[bold]Verification CSV saved to:[/bold] {output_csv}")
    console.print(f"[bold]Verification JSONL saved to:[/bold] {output_jsonl}")
    console.print(f"[bold]Verification artefacts saved in:[/bold] {verification_dir}")


@cli.command("summarize-metrics")
def summarize_metrics_command() -> None:
    """
    Build an end-to-end metrics summary for the current run.
    """
    results_dir = "results/runs"
    output_json = "results/runs/metrics_summary.json"
    output_csv = "results/runs/metrics_summary.csv"

    summary = build_metrics_summary(results_dir)

    write_metrics_summary_json(summary, output_json)
    write_metrics_summary_csv(summary, output_csv)

    table = Table(title="End-to-End Metrics Summary")
    table.add_column("Metric", style="bold")
    table.add_column("Value")

    table.add_row("Generated samples", str(summary["dataset"]["generated_samples"]))
    table.add_row(
        "Parse success rate",
        f'{summary["parse_check"]["parse_success_rate_percent"]}%',
    )
    table.add_row(
        "Duplicate rate",
        f'{summary["deduplication"]["duplicate_rate_percent"]}%',
    )
    table.add_row(
        "C0 Bandit findings",
        str(summary["bandit_c0_scan"]["total_findings"]),
    )
    table.add_row(
        "C1 active for patching",
        str(summary["rule_triage_c1"]["active_for_patching"]),
    )
    table.add_row(
        "C2 LLM valid response rate",
        f'{summary["llm_triage_c2"]["valid_response_rate_percent"]}%',
    )
    table.add_row(
        "Patch attempts",
        str(summary["patch_generation_c3"]["total_patch_attempts"]),
    )
    table.add_row(
        "Verified patch success rate",
        f'{summary["verification_c4"]["verified_patch_success_rate_percent"]}%',
    )
    table.add_row(
        "Regression rate",
        f'{summary["verification_c4"]["regression_rate_percent"]}%',
    )

    console.print(table)
    console.print(f"[bold]Metrics JSON saved to:[/bold] {output_json}")
    console.print(f"[bold]Metrics CSV saved to:[/bold] {output_csv}")


@cli.command("generate-report")
def generate_report_command() -> None:
    """
    Generate JSON and HTML reports for the current run.
    """
    results_dir = "results/runs"
    output_json = "results/runs/summary_report.json"
    output_html = "results/runs/summary_report.html"

    report = build_report_data(results_dir)

    write_report_json(report, output_json)
    write_report_html(report, output_html)
    summary = summarize_report_data(report)

    table = Table(title="Report Generation Summary")
    table.add_column("Artefact", style="bold")
    table.add_column("Count")

    for artefact, count in summary.items():
        table.add_row(str(artefact), str(count))

    console.print(table)
    console.print(f"[bold]Summary JSON saved to:[/bold] {output_json}")
    console.print(f"[bold]Summary HTML saved to:[/bold] {output_html}")


@cli.command("convert-real-prompts")
def convert_real_prompts_command() -> None:
    """
    Convert real SecurityEval and SALLM JSONL datasets into the internal
    SecurePatch-Py combined prompt format.
    """
    securityeval_input = "data/prompts/raw/securityeval/SecurityEval/dataset.jsonl"
    sallm_input = "data/prompts/raw/sallm/SALLM/Dataset/dataset.jsonl"
    output_jsonl = "data/prompts/combined/combined_prompts.jsonl"
    cwe_summary_json = "data/prompts/combined/combined_prompt_cwe_summary.json"

    securityeval_records = convert_securityeval(securityeval_input)
    sallm_records = convert_sallm(sallm_input)

    combined_records = securityeval_records + sallm_records

    write_combined_prompts_jsonl(combined_records, output_jsonl)

    source_summary = summarize_converted_prompts(combined_records)
    cwe_summary = summarize_cwe_counts(combined_records)

    with open(cwe_summary_json, "w", encoding="utf-8") as file:
        import json

        json.dump(cwe_summary, file, indent=2)

    table = Table(title="Real Prompt Conversion Summary")
    table.add_column("Source", style="bold")
    table.add_column("Count")

    for source, count in source_summary.items():
        table.add_row(str(source), str(count))

    console.print(table)
    console.print(f"[bold]Combined prompts saved to:[/bold] {output_jsonl}")
    console.print(f"[bold]CWE summary saved to:[/bold] {cwe_summary_json}")

    if source_summary.get("SecurityEval", 0) != 130:
        console.print(
            "[bold yellow]Note:[/bold yellow] SecurityEval count is "
            f"{source_summary.get('SecurityEval', 0)}, not 130. "
            "Use the actual downloaded dataset count unless your supervisor "
            "requires a different SecurityEval source file."
        )


@cli.command("generate-real-pilot")
@click.option(
    "--total-prompts",
    default=5,
    show_default=True,
    help="Number of real benchmark prompts to include in the pilot plan.",
)
@click.option(
    "--completions",
    default=2,
    show_default=True,
    help="Number of planned completions per prompt.",
)
def generate_real_pilot_command(total_prompts: int, completions: int) -> None:
    """
    Prepare a real benchmark pilot generation plan without calling an LLM.
    """
    prompts_file = "data/prompts/combined/combined_prompts.jsonl"
    output_jsonl = "results/runs/real_pilot_generation_plan.jsonl"
    output_csv = "results/runs/real_pilot_generation_plan.csv"
    output_dir = "data/generated/real_pilot"

    records = read_prompt_records(prompts_file)
    selected_prompts = select_balanced_pilot_prompts(
        records=records,
        total_prompts=total_prompts,
    )

    plan = build_generation_plan(
        selected_prompts=selected_prompts,
        completions_per_prompt=completions,
        model_name="not_configured_yet",
        temperature=0.0,
        top_p=1.0,
        max_tokens=1200,
        output_dir=output_dir,
        run_label="real_pilot_plan",
    )

    write_generation_plan_jsonl(plan, output_jsonl)
    write_generation_plan_csv(plan, output_csv)
    summary = summarize_generation_plan(plan)

    table = Table(title="Real Pilot Generation Plan Summary")
    table.add_column("Metric", style="bold")
    table.add_column("Count")

    for metric, count in summary.items():
        table.add_row(str(metric), str(count))

    console.print(table)
    console.print(f"[bold]Generation plan JSONL saved to:[/bold] {output_jsonl}")
    console.print(f"[bold]Generation plan CSV saved to:[/bold] {output_csv}")
    console.print(
        "[bold yellow]Note:[/bold yellow] No LLM was called. "
        "This only prepares the generation plan."
    )




@cli.command("generate-real-pilot-with-ollama")
def generate_real_pilot_with_ollama_command():
    """Generate real pilot Python samples using local Ollama."""
    from securepatch.code_generator_real import generate_real_pilot_with_ollama

    summary = generate_real_pilot_with_ollama()

    click.echo("Real pilot Ollama generation complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("parse-check-real-pilot")
def parse_check_real_pilot_command():
    """Parse-check real pilot generated Python files."""
    from securepatch.parser_check_real import parse_check_real_pilot

    summary = parse_check_real_pilot()

    click.echo("Real pilot parse-check complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("deduplicate-real-pilot")
def deduplicate_real_pilot_command():
    """Detect exact duplicate real pilot generated Python files."""
    from securepatch.deduplicator_real import deduplicate_real_pilot

    summary = deduplicate_real_pilot()

    click.echo("Real pilot deduplication complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("scan-bandit-real-pilot")
def scan_bandit_real_pilot_command():
    """Run Bandit scan on real pilot generated Python files."""
    from securepatch.scanner_bandit_real import scan_bandit_real_pilot

    summary = scan_bandit_real_pilot()

    click.echo("Real pilot Bandit scan complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("normalize-bandit-real-pilot")
def normalize_bandit_real_pilot_command():
    """Normalize Bandit findings for real pilot outputs."""
    from securepatch.normalizer_real import normalize_bandit_real_pilot

    summary = normalize_bandit_real_pilot()

    click.echo("Real pilot Bandit normalization complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("triage-rules-real-pilot")
def triage_rules_real_pilot_command():
    """Apply rule-based triage to real pilot findings."""
    from securepatch.triage_rules_real import triage_real_pilot_findings

    summary = triage_real_pilot_findings()

    click.echo("Real pilot rule triage complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("create-real-pilot-review-template")
def create_real_pilot_review_template_command():
    """Create a manual review template for real pilot findings."""
    from securepatch.manual_review_real import create_real_pilot_review_template

    summary = create_real_pilot_review_template()

    click.echo("Real pilot manual review template created")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("triage-llm-real-pilot")
def triage_llm_real_pilot_command():
    """Run Ollama-based LLM triage for real pilot findings."""
    from securepatch.triage_llm_real import triage_real_pilot_with_ollama

    summary = triage_real_pilot_with_ollama()

    click.echo("Real pilot Ollama LLM triage complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("select-real-pilot-patch-candidates")
def select_real_pilot_patch_candidates_command():
    """Select real pilot findings that should be patched."""
    from securepatch.patch_selector_real import select_real_pilot_patch_candidates

    summary = select_real_pilot_patch_candidates()

    click.echo("Real pilot patch candidate selection complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("patch-real-pilot")
def patch_real_pilot_command():
    """Generate real pilot patches using local Ollama."""
    from securepatch.patch_llm_real import generate_real_pilot_patches

    summary = generate_real_pilot_patches()

    click.echo("Real pilot Ollama patch generation complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("verify-real-pilot-patches")
def verify_real_pilot_patches_command():
    """Verify real pilot patches with parse-check and Bandit."""
    from securepatch.verifier_real import verify_real_pilot_patches

    summary = verify_real_pilot_patches()

    click.echo("Real pilot patch verification complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("summarize-real-pilot-metrics")
def summarize_real_pilot_metrics_command():
    """Build metrics summary for the real pilot run."""
    from securepatch.metrics_real import summarize_real_pilot_metrics

    metrics = summarize_real_pilot_metrics()

    click.echo("Real pilot metrics summary complete")
    for key, value in metrics.items():
        click.echo(f"{key}: {value}")




@cli.command("generate-real-pilot-report")
def generate_real_pilot_report_command():
    """Generate JSON and HTML reports for the real pilot run."""
    from securepatch.reporter_real import generate_real_pilot_report

    summary = generate_real_pilot_report()

    click.echo("Real pilot report generation complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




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




@cli.command("parse-check-full")
def parse_check_full_command():
    """Parse-check full generated Python corpus."""
    from securepatch.parser_check_full import parse_check_full_corpus

    summary = parse_check_full_corpus()

    click.echo("Full corpus parse-check complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("deduplicate-full")
def deduplicate_full_command():
    """Detect exact duplicate files in the full valid generated corpus."""
    from securepatch.deduplicator_full import deduplicate_full_corpus

    summary = deduplicate_full_corpus()

    click.echo("Full corpus deduplication complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("scan-bandit-full")
def scan_bandit_full_command():
    """Run Bandit scan on the full valid generated corpus."""
    from securepatch.scanner_bandit_full import scan_bandit_full_corpus

    summary = scan_bandit_full_corpus()

    click.echo("Full corpus Bandit scan complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("normalize-bandit-full")
def normalize_bandit_full_command():
    """Normalize Bandit findings for the full generated corpus."""
    from securepatch.normalizer_full import normalize_bandit_full_corpus

    summary = normalize_bandit_full_corpus()

    click.echo("Full corpus Bandit normalization complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("triage-rules-full")
def triage_rules_full_command():
    """Apply rule-based triage to full corpus findings."""
    from securepatch.triage_rules_full import triage_full_corpus_findings

    summary = triage_full_corpus_findings()

    click.echo("Full corpus rule triage complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("create-full-review-template")
def create_full_review_template_command():
    """Create a manual review template for full corpus findings."""
    from securepatch.manual_review_full import create_full_review_template

    summary = create_full_review_template()

    click.echo("Full corpus manual review template created")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("select-full-patch-eval-subset")
def select_full_patch_eval_subset_command():
    """Select a feasible full-corpus subset for LLM triage and patching."""
    from securepatch.subset_selector_full import select_full_patch_eval_subset

    summary = select_full_patch_eval_subset()

    click.echo("Full corpus patch evaluation subset selected")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("triage-llm-full-subset")
def triage_llm_full_subset_command():
    """Run Ollama-based LLM triage on the full-corpus patch evaluation subset."""
    from securepatch.triage_llm_full import triage_full_subset_with_ollama

    summary = triage_full_subset_with_ollama()

    click.echo("Full subset Ollama LLM triage complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("select-full-patch-candidates")
def select_full_patch_candidates_command():
    """Select full-corpus patch candidates from LLM triage results."""
    from securepatch.patch_selector_full import select_full_patch_candidates

    summary = select_full_patch_candidates()

    click.echo("Full corpus patch candidate selection complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("patch-full-subset")
def patch_full_subset_command():
    """Generate patches for the full-corpus patch evaluation subset using local Ollama."""
    from securepatch.patch_llm_full import generate_full_patches

    summary = generate_full_patches()

    click.echo("Full subset Ollama patch generation complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("verify-full-patches")
def verify_full_patches_command():
    """Verify full-subset patches with parse-check and Bandit."""
    from securepatch.verifier_full import verify_full_patches

    summary = verify_full_patches()

    click.echo("Full subset patch verification complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")




@cli.command("summarize-full-metrics")
def summarize_full_metrics_command():
    """Build metrics summary for the full experiment."""
    from securepatch.metrics_full import summarize_full_metrics

    metrics = summarize_full_metrics()

    click.echo("Full metrics summary complete")
    for key, value in metrics.items():
        click.echo(f"{key}: {value}")




@cli.command("generate-full-report")
def generate_full_report_command():
    """Generate JSON and HTML reports for the full experiment."""
    from securepatch.reporter_full import generate_full_report

    summary = generate_full_report()

    click.echo("Full report generation complete")
    for key, value in summary.items():
        click.echo(f"{key}: {value}")


if __name__ == "__main__":
    cli()