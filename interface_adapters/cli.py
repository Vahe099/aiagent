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
@click.argument("image_path", type=click.Path(exists=True))
@click.pass_context
def single_run(ctx: click.Context, image_path: str) -> None:
    agent_config = ctx.obj["agent_config"]
    llm_gateway = ctx.obj["llm_gateway"]

    use_case = SingleRunUseCase(llm_gateway)
    result = use_case.execute(image_path, agent_config)

    if result.success:
        click.echo(f"[{result.provider} / {result.model}] {result.image_path}\n")
        click.echo(result.response)
    else:
        click.echo(f"Error: {result.error}", err=True)
        sys.exit(1)


@cli.command(name="batch_run")
@click.option("--images-file", default=None, type=click.Path(exists=True), help="JSON file with array of image paths")
@click.option("--output", default=None, type=click.Path(), help="Write JSON results to this file")
@click.pass_context
def batch_run(ctx: click.Context, images_file: str, output: str) -> None:
    agent_config = ctx.obj["agent_config"]
    llm_gateway = ctx.obj["llm_gateway"]

    if images_file:
        from interface_adapters.config_loader import FileImagesLoader
        image_paths = FileImagesLoader(images_file).load_images()
    else:
        image_paths = list(agent_config.images)

    if not image_paths:
        click.echo("No images provided. Use --images-file or add 'images' to agent.json.", err=True)
        sys.exit(1)

    use_case = BatchRunUseCase(llm_gateway)
    results = use_case.execute(image_paths, agent_config)

    serialized = [
        {
            "image_path": r.image_path,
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
