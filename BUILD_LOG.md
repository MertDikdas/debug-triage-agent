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

## Attempt 2 — Visible Tool Usage

### Change

Added console logging to the filesystem tools so I could see which directories and files the agent inspected during debugging.

### Test

I ran the same PostgreSQL debugging scenario again.

### Result

The agent successfully used the filesystem connection and visibly inspected the real TaskForge project.

It read files including:

* `api-service/src/main/resources/application.yaml`
* `worker-service/src/main/resources/application.yaml`
* Maven configuration files
* database migration files

The agent then used information from those files to identify the configured PostgreSQL URL, username, database name, environment variable overrides, and possible migration-related issues.

### What improved

The tool calls are now visible in the terminal, so it is clear that the agent is using the real project instead of answering only from general knowledge.

### New issue noticed

The agent explores more files and directories than necessary before producing an answer.

For example, it inspected several Java directories and migration files even though the main PostgreSQL connection settings were already available in the two `application.yaml` files.

### Next improvement

Improve the agent instructions so it starts with the files most likely related to the reported problem and expands its search only when the initial evidence is not enough.

## Attempt 3 — Targeted File Search

### Problem

The previous version completed the debugging task successfully, but it explored many unrelated directories and files before producing the result.

For a PostgreSQL connection problem, it inspected Java packages, migration directories, tests, and other files even though the main connection configuration was available in the application configuration files.

### Change

Added a new read-only tool:

* `search_project_files`

This tool allows the agent to search the project for relevant file names and paths before reading files.

I also changed the agent instructions so it should identify the type of evidence it needs first and inspect the smallest number of relevant files.

### Test

I ran the same PostgreSQL connection scenario again.

### Result

The agent searched specifically for:

* application configuration
* Docker Compose configuration
* Maven files
* Gradle files

It then read:

* `api-service/src/main/resources/application.yaml`
* `worker-service/src/main/resources/application.yaml`
* `api-service/pom.xml`
* `worker-service/pom.xml`
* root `pom.xml`

The agent did not explore unrelated Java packages or migration directories.

It successfully identified the configured PostgreSQL connection values, environment variable overrides, database dependencies, and the absence of a Docker Compose file.

### Conclusion

The targeted search reduced unnecessary filesystem exploration while keeping the debugging result useful and based on real project evidence.

## Attempt 4 — RabbitMQ Evaluation

### Goal

Test whether the agent can investigate a different type of problem instead of only handling the PostgreSQL scenario used during development.

### Test

Input:

`RabbitMQ returns ACCESS_REFUSED when the worker service starts. Investigate the project and find the most likely configuration problem.`

### Result

The agent searched the real TaskForge project for RabbitMQ-related configuration and inspected files including:

* `worker-service/src/main/resources/application.yaml`
* `worker-service/src/main/java/com/taskforge/worker/messaging/RabbitTopologyConfig.java`
* `api-service/src/main/resources/application.yaml`
* `api-service/src/main/java/com/taskforge/api/messaging/RabbitTopologyConfig.java`

It identified that both services default to the RabbitMQ username and password `taskforge`.

The agent correctly explained that `ACCESS_REFUSED` most likely means the broker credentials or virtual-host permissions do not match the application configuration.

It also noticed that the repository does not contain enough information to verify the actual RabbitMQ broker users and permissions.

Instead of claiming a definite answer, it stated that this information could not be confirmed from the available project files.

### Conclusion

The agent successfully handled a second debugging scenario and used project-specific evidence rather than relying only on general knowledge.

This test also showed that the agent can acknowledge when the available evidence is insufficient instead of inventing missing configuration.
