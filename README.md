# Debug Triage Agent

A small AI agent that investigates errors in Spring Boot projects using evidence from the real project files.

This project was built as an MVP for the FlyRank AI Fluency internship agent assignment.

## What It Does

The agent receives a debugging problem such as:

> RabbitMQ returns ACCESS_REFUSED when the worker service starts.

It then:

1. Understands the reported problem.
2. Searches the connected Spring Boot project for relevant files.
3. Reads the files it considers useful.
4. Uses evidence from those files to form a diagnosis.
5. Separates confirmed information from likely causes.
6. Suggests the next debugging step.

The agent does not modify project files.

## Example

Input:

```text
RabbitMQ returns ACCESS_REFUSED when the worker service starts.
Investigate the project and find the most likely configuration problem.
```

The agent inspected files such as:

```text
worker-service/src/main/resources/application.yaml
worker-service/src/main/java/com/taskforge/worker/messaging/RabbitTopologyConfig.java
api-service/src/main/resources/application.yaml
```

It found the RabbitMQ credentials configured by the application and explained that the error was most likely related to broker credentials or virtual-host permissions.

When it could not verify the actual RabbitMQ broker configuration from the repository, it explicitly said that the available evidence was insufficient instead of inventing an answer.

## Tools

The agent currently has three read-only filesystem tools:

### `list_project_files`

Lists files and directories inside the connected project.

### `search_project_files`

Searches the project for files whose paths match a query.

For example:

```text
application
rabbit
pom.xml
docker-compose
```

### `read_project_file`

Reads a selected text file from the project.

## Safety

Filesystem access is restricted to the configured project directory.

The agent cannot access arbitrary locations outside that directory.

Files that may contain sensitive information are also blocked, including:

```text
.env
*.key
*.pem
*.p12
*.pfx
```

The current MVP is read-only.

It cannot:

* modify files
* delete files
* run destructive terminal commands
* push Git commits
* modify databases
* modify cloud infrastructure

## Project Structure

```text
debug-triage-agent/
├── agent.py
├── tools.py
├── requirements.txt
├── BUILD_LOG.md
├── README.md
├── .env.example
└── .gitignore
```

## Setup

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file based on `.env.example`:

```env
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=your_model
PROJECT_PATH=/path/to/your/spring-boot-project
```

The real `.env` file is ignored by Git and should never be committed.

## Run

Start the agent with:

```bash
python agent.py
```

Then describe a debugging problem when prompted.

Example:

```text
Describe the error/problem:
> The application cannot connect to PostgreSQL. Investigate the project configuration and find possible causes.
```

## MVP Scope

The original design included:

* filesystem access
* terminal tools
* Git access
* log analysis

For the first MVP, I intentionally reduced the scope to:

* filesystem access
* user-provided errors or logs
* AI diagnosis

The goal was to get the core debugging loop working end to end before adding more tools.

Terminal and Git tools were postponed because they were not required to demonstrate the core job of investigating a project and producing an evidence-based debugging direction.

## Evaluation Scenarios Tested

### PostgreSQL Connection Problem

The agent successfully inspected the project's application configuration and identified database connection settings and possible configuration problems.

### RabbitMQ ACCESS_REFUSED

The agent found RabbitMQ-related configuration and correctly identified authentication or virtual-host permissions as the most likely source of the problem.

It also correctly acknowledged that broker-side user configuration could not be verified using repository files alone.

## Build Log

Development iterations, problems, scope changes, and test results are documented in `BUILD_LOG.md`.

## Current Status

The MVP can complete its core job end to end:

```text
Debugging problem
        ↓
AI agent
        ↓
Filesystem tools
        ↓
Real Spring Boot project
        ↓
Relevant project evidence
        ↓
Diagnosis and next debugging step
```
