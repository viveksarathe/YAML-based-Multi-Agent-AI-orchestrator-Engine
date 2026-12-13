"""Run a real sequential workflow with deterministic agents and local JSON memory."""

import argparse
import asyncio
import json
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from app.core.yaml_parser import load_and_parse
from app.engine.memory import SharedMemory
from app.engine.orchestrator import Orchestrator


class DemoAgent:
    def __init__(self, config, fail_editor):
        self.id = config.id
        self.role = config.role
        self.fail_editor = fail_editor

    async def execute(self, context):
        if self.id == "reviewer":
            return "The deployment checklist is missing a rollback step."
        if self.id == "editor":
            if self.fail_editor:
                raise RuntimeError("Simulated editor timeout")
            return f"Before release: {context['previous_outputs']['reviewer']}"
        return context["previous_outputs"]["editor"]


async def run(fail_editor):
    config = load_and_parse(Path(__file__).with_name("offline-review.yaml"))

    def build_agents(config):
        return {agent.id: DemoAgent(agent, fail_editor) for agent in config.agents}

    with TemporaryDirectory() as memory_dir:
        memory = partial(SharedMemory, memory_dir=memory_dir, use_vector_db=False)
        with patch("app.engine.orchestrator.SharedMemory", memory), patch(
            "app.engine.orchestrator.create_agents_from_config", build_agents
        ):
            runner = Orchestrator(config)
        result = await runner.execute("Review the deployment checklist.")
        saved = Path(memory_dir, f"{result.workflow_id}.json").is_file()
        print(json.dumps({
            "success": result.success,
            "final_output": result.final_output,
            "completed_agents": list(result.agent_outputs),
            "error": result.error,
            "history_saved": saved,
        }, indent=2))
        return 0 if result.success else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fail-editor", action="store_true", help="Simulate a failure in the second step.")
    args = parser.parse_args()
    raise SystemExit(asyncio.run(run(args.fail_editor)))
