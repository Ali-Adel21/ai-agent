# AI Coding Agent

A Python command-line coding agent that uses an OpenAI-compatible
tool-calling API to explore a project, read files, make edits, and
execute Python scripts.

The project demonstrates an agent loop: the model receives a task,
chooses tools when needed, observes their results, and continues until
it can provide a final response.

## Features

-   **Project exploration** --- list files and directories in a
    configured workspace.
-   **File reading** --- inspect source files, with large files
    truncated at a configurable character limit.
-   **File editing** --- create or overwrite files and automatically
    create parent directories.
-   **Python execution** --- run Python scripts in the configured
    workspace and capture their output.
-   **Tool calling** --- expose tools to the model through function
    schemas and dispatch model-generated calls.
-   **Streaming responses** --- print model output as it arrives.
-   **Retry handling** --- retry rate-limited API requests with
    increasing delays.
-   **Verbose mode** --- inspect tool calls, tool results, and token
    usage.

## How it works

1.  You provide a coding task as a command-line argument.
2.  The agent sends the conversation, system prompt, and available tool
    definitions to the model.
3.  The model can request one or more tools:
    -   `get_files_info`
    -   `get_file_content`
    -   `write_file`
    -   `run_python_file`
4.  The agent executes the requested tools and appends their results to
    the conversation.
5.  The loop continues until the model responds without requesting more
    tools, or the maximum iteration count is reached.

## Project structure

``` text
ai-agent/
├── functions/
│   ├── get_files_info.py       # List workspace files and directories
│   ├── get_file_content.py     # Read a workspace file
│   ├── run_python_file.py      # Execute a Python script
│   └── write_file.py           # Create or overwrite a workspace file
├── call_function.py            # Tool definitions and function dispatcher
├── config.py                   # Workspace and agent limits
├── main.py                     # CLI entry point and agent loop
├── prompts.py                  # System instructions for the agent
├── pyproject.toml              # Project metadata and dependencies
├── uv.lock                     # Locked dependency versions
└── README.md
```

## Requirements

-   Python **3.13 or newer**
-   An API key accepted by the NVIDIA API endpoint configured in
    `main.py`
-   [uv](https://docs.astral.sh/uv/) (recommended for dependency
    management)

## Setup

### 1. Clone the repository

``` bash
git clone https://github.com/Ali-Adel21/ai-agent.git
cd ai-agent
```

### 2. Install dependencies

Using `uv`:

``` bash
uv sync
```

Alternatively, create a virtual environment and install the project:

``` bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**

``` powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

``` bash
source .venv/bin/activate
```

Then install:

``` bash
pip install -e .
```

### 3. Configure your API key

Create a `.env` file in the repository root:

``` env
OPENROUTER_API_KEY=your_api_key_here
```

## Usage

Run the agent from the repository root:

``` bash
uv run python main.py "Find and fix the bug in the calculator"
```

Or, with your virtual environment activated:

``` bash
python main.py "Explain how this project works"
```

Enable verbose output to inspect tool calls and token usage:

``` bash
uv run python main.py "Add input validation to the calculator" --verbose
```

The task is passed as a single positional argument. Quote prompts that
contain spaces.

## Available tools

  -----------------------------------------------------------------------------
  Tool                                      Description
  ----------------------------------------- -----------------------------------
  `get_files_info(directory=".")`           Lists entries in a workspace
                                            directory, including file size and
                                            whether each entry is a directory.

  `get_file_content(file_path)`             Reads a text file, truncating
                                            content beyond `MAX_CHARS`.

  `write_file(file_path, content)`          Writes a file and creates missing
                                            parent directories.

  `run_python_file(file_path, args=None)`   Runs a Python file with optional
                                            string arguments and returns its
                                            output.
  -----------------------------------------------------------------------------

## Configuration

The current settings are defined in `config.py`:

  ------------------------------------------------------------------------
  Setting                                    Default Purpose
  --------------------- ---------------------------- ---------------------
  `WORKING_DIR`                       `./calculator` Directory the agent
                                                     can access through
                                                     its file tools.

  `MAX_CHARS`                               `10,000` Maximum number of
                                                     characters returned
                                                     when reading a file.

  `MAX_ITERATIONS`                              `20` Maximum number of
                                                     model/tool
                                                     interaction cycles.
  ------------------------------------------------------------------------

To work on a different project, change `WORKING_DIR` to the intended
workspace path. Run the agent from the repository root unless you have
adjusted that path.

