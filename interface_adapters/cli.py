import json
import sys

import click

from use_cases.batch_run import BatchRunUseCase
from use_cases.single_run import SingleRunUseCase


@click.group()
@click.pass_context
def cli(ctx: click.Context) -> None:
    ctx.ensure_object(dict)


@cli.command(name="single_run")
@click.argument("prompt")
@click.pass_context
def single_run(ctx: click.Context, prompt: str) -> None:
    agent_config = ctx.obj["agent_config"]
    llm_gateway = ctx.obj["llm_gateway"]

    use_case = SingleRunUseCase(llm_gateway)
    result = use_case.execute(prompt, agent_config)

    if result.success:
        click.echo(f"[{result.provider} / {result.model}]\n")
        click.echo(result.response)
    else:
        click.echo(f"Error: {result.error}", err=True)
        sys.exit(1)


@cli.command(name="batch_run")
@click.option("--prompts-file", default=None, type=click.Path(exists=True), help="JSON file with array of prompts")
@click.option("--output", default=None, type=click.Path(), help="Write JSON results to this file")
@click.pass_context
def batch_run(ctx: click.Context, prompts_file: str, output: str) -> None:
    agent_config = ctx.obj["agent_config"]
    llm_gateway = ctx.obj["llm_gateway"]

    if prompts_file:
        from interface_adapters.config_loader import FilePromptsLoader
        prompts = FilePromptsLoader(prompts_file).load_prompts()
    else:
        prompts = list(agent_config.prompts)

    if not prompts:
        click.echo("No prompts provided. Use --prompts-file or add 'prompts' to agent.json.", err=True)
        sys.exit(1)

    use_case = BatchRunUseCase(llm_gateway)
    results = use_case.execute(prompts, agent_config)

    serialized = [
        {
            "prompt": r.prompt,
            "response": r.response,
            "provider": r.provider,
            "model": r.model,
            "success": r.success,
            "error": r.error,
        }
        for r in results
    ]

    json_output = json.dumps(serialized, indent=2, ensure_ascii=False)

    if output:
        with open(output, "w", encoding="utf-8") as f:
            f.write(json_output)
        click.echo(f"Results written to {output}")
    else:
        click.echo(json_output)

    if any(not r.success for r in results):
        sys.exit(1)
