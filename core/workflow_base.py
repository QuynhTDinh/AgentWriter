
import abc
from typing import List, Dict, Any
from core.skill_base import BaseSkill, SkillError

class BaseWorkflow(abc.ABC):
    """
    Abstract Base Class for Workflows.
    A Workflow allows chaining multiple Skills together.
    """
    def __init__(self, name: str):
        self.name = name
        self.steps: List[BaseSkill] = []
        self.context: Dict[str, Any] = {}

    def add_step(self, skill: BaseSkill):
        """Adds a skill to the workflow sequence."""
        self.steps.append(skill)

    def set_context(self, initial_context: Dict[str, Any]):
        """Sets the initial context."""
        self.context = initial_context.copy()

    def execute(self) -> Dict[str, Any]:
        """
        Runs all skills in sequence.
        Returns the final context.
        """
        print(f"\n=== [Workflow] Starting: {self.name} ===")
        
        for i, skill in enumerate(self.steps):
            try:
                # Execute skill
                result = skill.run(self.context)
                
                # Merge result into context
                if result:
                    self.context.update(result)
                    
            except SkillError as e:
                print(f"[Workflow Error] Step {i+1} ({skill.name}) failed.")
                # Decision point: Stop or Continue? For now, we stop.
                raise e
        
        print(f"=== [Workflow] Completed: {self.name} ===\n")
        return self.context
