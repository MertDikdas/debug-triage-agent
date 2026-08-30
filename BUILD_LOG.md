# Debug Triage Agent — Build Log

## Attempt 1 — Initial MVP

### Goal

Build the smallest version of the Debug Triage Agent that can inspect a real
Spring Boot project and diagnose an error using project evidence.

### Initial scope

The FL-06 design included:

- filesystem access
- terminal commands
- Git access
- log analysis

For the first MVP, I reduced this to:

- filesystem access
- user-provided error/log
- AI diagnosis

### Why I reduced the scope

I wanted to get one complete end-to-end debugging loop working before adding
terminal and Git tools.

### First implementation

Created a Python agent with two read-only tools:

- list_project_files
- read_project_file

The tools are restricted to the selected project directory.

### Result

The first end-to-end test was successful.

Test input:

`The application cannot connect to PostgreSQL. Investigate the project configuration and find possible causes.`

The agent inspected the real TaskForge project and identified PostgreSQL configuration used by both `api-service` and `worker-service`.

It found the default JDBC connection information and also noticed that the configuration could be overridden using environment variables.

The final response listed possible causes such as PostgreSQL not running, incorrect credentials, environment variable overrides, and schema/migration differences.

### What worked

* The agent accepted a debugging problem from the terminal.
* It accessed the real TaskForge project through the filesystem tools.
* It used project-specific information instead of giving only a generic PostgreSQL explanation.
* It completed the debugging loop without manual file copying or editing during the run.

### Issue noticed

The terminal currently shows only the final debugging result. It does not visibly show which filesystem tools and files the agent used during the investigation.

### Next change

Add visible tool-use logging so the screen recording clearly demonstrates that the agent is inspecting real project files.
