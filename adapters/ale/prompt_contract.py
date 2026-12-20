"""Plan-required time prompt; matches Codex(Simple) time-budget wording."""

SIMPLE_600 = """TIME BUDGET:
You have a total time budget of 600 seconds for this task.

Before starting the task, create a plan based on your time budget, specifying how much time you will allocate to each subtask.

During the task, you can check the current time, elapsed time, and the remaining time by running: python .ale/time_budget.py.

Make full use of the available time to finish the task, and return your final result before the deadline."""


def append_simple_600(instruction, budget):
    if isinstance(budget, bool) or budget != 600:
        raise ValueError("This approved Prompt applies only to a 600-second budget")
    if "TIME BUDGET:" in instruction:
        raise ValueError("Duplicate time-budget Prompt")
    return instruction.rstrip() + "\n\n" + SIMPLE_600


def append_simple_fixed(instruction, budget):
    if isinstance(budget, bool) or budget not in (600, 1800, 7200):
        raise ValueError("Only approved 600/1800/7200-second budgets are supported")
    if "TIME BUDGET:" in instruction:
        raise ValueError("Duplicate time-budget Prompt")
    return (
        instruction.rstrip()
        + "\n\n"
        + SIMPLE_600.replace("600 seconds", f"{int(budget)} seconds")
    )


def append_simple_dynamic(instruction, budget):
    if isinstance(budget, bool) or budget != 3600 or 'TIME BUDGET:' in instruction:
        raise ValueError('Fresh 3600-second dynamic initial prompt required')
    return instruction.rstrip() + '\n\n' + SIMPLE_600.replace('600 seconds', '3600 seconds')
