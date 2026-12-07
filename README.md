# Patterns of Distributed Systems

This is a repository where I explore patterns commonly found in Distributed
System with the goal of understanding how each patterns work, the problem that
they solve, and their limitations.

This repository follows the book named [Patterns of Distributed Systems](https://martinfowler.com/articles/patterns-of-distributed-systems/)
written by Unmesh Joshi. For each pattern, I develop a small proof-of-concept
example using Python and Docker containers.

## Requirements

- Docker engine
- Python 3.13+

## Before running the examples

1. Open up a terminal and locate yourself on the root directory of this
   repository.

```bash
cd /path/to/patterns-of-distributed-systems
```

2. Create a Python virtual environment.

```bash
python -m venv .venv
```

3. Activate the virtual environment.

```bash
source .venv/bin/activate
```

4. Install the required dependencies.

```bash
python -m pip install -r requirements.txt
```

# Sections

- [3. Write-Ahead Log](./03_write-ahead-log/README.md)

# AI statement

The tests and documentation in this repository were written with the assistance
of Claude. The example implementations of each pattern are my own work.
