import rich_click as click
import rich_click.rich_click as rc

rc.THEME = "star-slim"


@click.group(
    name="garmin_local",
    help="Tool to manage and visualize fit files from a Garmin device",
    no_args_is_help=True,
)
@click.pass_context
def cli(ctx):
    ctx.ensure_object(dict)
