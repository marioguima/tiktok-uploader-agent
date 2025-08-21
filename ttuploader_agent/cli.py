from __future__ import annotations
import sys
import json
import typer
import logging

from .models import UploadPayload, AgentResult
from .core import upload_with_retries
from .logging_utils import configure_logger

app = typer.Typer(add_completion=False, help="Agent CLI para upload no TikTok")


@app.command("upload")
def cmd_upload(
    stdin: bool = typer.Option(
        False, "--stdin", help="Lê payload JSON do stdin"),
    payload_file: str = typer.Option(
        "", "--file", "-f", help="Caminho para payload JSON"),
    log_json: bool = typer.Option(
        None, help="Força logs JSON (sobrepõe payload)"),
    log_level: str = typer.Option(
        "INFO", help="Nível de log: DEBUG/INFO/WARN/ERROR"),
):
    """
    Executa upload único conforme payload JSON.
    Saída do processo é um JSON (linha única) com status ok/error.
    """
    try:
        if stdin:
            data = sys.stdin.read()
        elif payload_file:
            with open(payload_file, "r", encoding="utf-8") as f:
                data = f.read()
        else:
            typer.echo(
                '{"status":"error","code":"NO_PAYLOAD","message":"Use --stdin ou --file"}')
            raise typer.Exit(code=2)

        payload_dict = json.loads(data)
        payload = UploadPayload.model_validate(payload_dict)

        # Logging
        json_logs = payload.log_json if log_json is None else bool(log_json)
        level = getattr(logging, log_level.upper(), logging.INFO)
        logger = configure_logger(json_logs, level)

        result: AgentResult = upload_with_retries(payload, logger)
        typer.echo(result.model_dump_json())
        raise typer.Exit(code=0 if result.status == "ok" else 1)

    except Exception as e:
        err = AgentResult(status="error", code="CLI_EXCEPTION", message=str(e))
        typer.echo(err.model_dump_json())
        raise typer.Exit(code=1)


@app.command("validate")
def cmd_validate(
    stdin: bool = typer.Option(
        False, "--stdin", help="Lê payload JSON do stdin"),
    payload_file: str = typer.Option(
        "", "--file", "-f", help="Caminho para payload JSON"),
):
    """
    Apenas valida o payload e imprime de volta normalizado (não faz upload).
    """
    try:
        if stdin:
            data = sys.stdin.read()
        elif payload_file:
            with open(payload_file, "r", encoding="utf-8") as f:
                data = f.read()
        else:
            typer.echo(
                '{"status":"error","code":"NO_PAYLOAD","message":"Use --stdin ou --file"}')
            raise typer.Exit(code=2)

        payload_dict = json.loads(data)
        payload = UploadPayload.model_validate(payload_dict)
        typer.echo(payload.model_dump_json())
    except Exception as e:
        typer.echo(json.dumps(
            {"status": "error", "code": "VALIDATION_ERROR", "message": str(e)}))
        raise typer.Exit(code=1)


@app.command("version")
def cmd_version():
    from . import __version__
    typer.echo(__version__)


if __name__ == "__main__":
    app()
