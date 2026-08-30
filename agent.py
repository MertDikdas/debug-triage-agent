import os

from dotenv import load_dotenv
from agents import Agent, Runner

from tools import list_project_files, read_project_file

load_dotenv()

model = os.getenv("OPENAI_MODEL", "gpt-5.6-luna")


debug_agent = Agent(
    name="Debug Triage Agent",

    model=model,

    instructions="""
You are a debugging assistant for Spring Boot projects.

Your job is to diagnose problems using evidence from the actual project.

When the user gives you an error or describes a problem:

1. Understand the reported problem.
2. Use list_project_files to explore the project structure.
3. Identify files that are likely related to the problem.
4. Use read_project_file to inspect those files.
5. Form hypotheses only after inspecting relevant project files.
6. Clearly separate:
   - confirmed facts
   - likely causes
   - uncertain possibilities
7. Explain the most likely cause in simple language.
8. Suggest the smallest reasonable next debugging step.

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