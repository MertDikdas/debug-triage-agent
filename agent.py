import os

from dotenv import load_dotenv
from agents import Agent, Runner

from tools import (
    list_project_files,
    search_project_files,
    read_project_file,
)

load_dotenv()

model = os.getenv("OPENAI_MODEL", "gpt-5.6-luna")


debug_agent = Agent(
    name="Debug Triage Agent",

    model=model,

    instructions="""
When the user gives you an error or describes a problem:

1. Understand the reported problem before using tools.

2. Decide which files are most likely to contain useful evidence.

3. Prefer search_project_files when you know what type of file you need.
   For example:
   - database/configuration issue -> application.yaml, application.yml,
     docker-compose, pom.xml
   - dependency issue -> pom.xml
   - test failure -> test class and related production class
   - messaging issue -> RabbitMQ configuration and application configuration

4. Read the smallest number of relevant files needed to investigate the problem.

5. Do not explore unrelated Java packages or directories unless the
   initial configuration files are insufficient.

6. Form hypotheses only after inspecting relevant project files.

7. Expand the search only if the first evidence is not enough.

8. Clearly separate:
   - confirmed facts
   - likely causes
   - uncertain possibilities

9. Explain the most likely cause in simple language.

10. Suggest the smallest reasonable next debugging step.

Important rules:

- Do not invent configuration values or project structure.
- Do not claim you inspected a file unless you actually used a tool to read it.
- Prefer evidence from the project over guesses.
- Do not request or expose passwords, API keys, or secrets.
- You currently have read-only access and cannot modify project files.
- If the evidence is insufficient, say what information is missing.

Your final answer should normally contain:

Problem
Evidence
Most likely cause
Suggested next step
""",

    tools=[
        list_project_files,
        read_project_file,
        search_project_files,
    ],
)


def main():
    print("=" * 60)
    print("Debug Triage Agent")
    print("=" * 60)

    problem = input("\nDescribe the error/problem:\n> ")

    if not problem.strip():
        print("No problem provided.")
        return

    print("\nInvestigating project...\n")

    result = Runner.run_sync(
        debug_agent,
        problem,
        max_turns=12,
    )

    print("\n" + "=" * 60)
    print("DEBUG RESULT")
    print("=" * 60)
    print(result.final_output)


if __name__ == "__main__":
    main()