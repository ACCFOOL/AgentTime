"""Process-local hooks for the opt-in Agent, without changing frozen Harbor."""

PROMPT_VERSION = "simple-time-budget-planning-20260926"


def time_budget_prompt(duration_s: float) -> str:
    seconds = format(duration_s, "g")
    return (
        "TIME BUDGET:\n"
        f"You have a total time budget of {seconds} seconds for this task.\n\n"
        "Before starting the task, create a plan based on your time budget, "
        "specifying how much time you will allocate to each subtask.\n\n"
        "During the task, you can check the current time, elapsed time, and the "
        "remaining time by running: python .ale/time_budget.py.\n\n"
        "Make full use of the available time to finish the task, and return "
        "your final result before the deadline."
    )


def install():
    from harbor.trial.time_budget import AgentTimeBudget
    from harbor.trial.trial import Trial

    if getattr(Trial, "_deepseek_dataset_hooks", False):
        return
    original = Trial._default_agent_env_mounts
    original_prompt = AgentTimeBudget.prompt_contract

    def prompt(self, **kwargs):
        # Only the non-continuation inventory uses this experiment condition.
        if kwargs.get("is_continuation") or kwargs.get("continue_until_timeout"):
            return original_prompt(self, **kwargs)
        if kwargs["remaining_sec"] < 0:
            raise ValueError("remaining_sec must be non-negative")
        return time_budget_prompt(self.duration_s)

    def mounts(self):
        result = original(self)
        if self.config.agent.import_path == "dsh.agent:HarnessAgent":
            # Scoring runs in the dataset's separate private verifier. Its public
            # output directory also must not be writable by the Agent.
            result = [m for m in result if m["target"] != "/logs/verifier"]
        return result

    Trial._default_agent_env_mounts = mounts
    AgentTimeBudget.prompt_contract = prompt
    Trial._deepseek_dataset_hooks = True  # ty: ignore[unresolved-attribute]
