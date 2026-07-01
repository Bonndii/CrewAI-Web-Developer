from crewai import Agent, LLM
from family.custom_tools import (
    create_project_structure,
    list_project_files,
    read_file_content,
    write_code_to_file,
)
import os, yaml

api_key = os.getenv("OPENROUTER_API_KEY")
dir = os.path.dirname(__file__)

with open(os.path.join(dir, "config", "agents.yaml"), encoding="utf-8") as f:
    agents_cfg = yaml.safe_load(f)

def llm() -> LLM:
    return LLM(
        model="openrouter/qwen/qwen3.7-max",
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key
    )

manager = Agent(
    config=agents_cfg["manager"],
    verbose=True,
    llm=llm(),
    tools=[],
    allow_delegation=False,
)

architect = Agent(
    config=agents_cfg["architect"],
    verbose=True,
    llm=llm(),
    tools=[],
    allow_delegation=False,
)

backend_developer = Agent(
    config=agents_cfg["backend_developer"],
    verbose=True,
    llm=llm(),
    tools=[write_code_to_file],
    allow_delegation=False,
)

api_reviewer = Agent(
    config=agents_cfg["api_reviewer"],
    verbose=True,
    llm=llm(),
    tools=[read_file_content],
    allow_delegation=False,
)

frontend_developer = Agent(
    config=agents_cfg["frontend_developer"],
    verbose=True,
    llm=llm(),
    tools=[write_code_to_file],
    allow_delegation=False,
)