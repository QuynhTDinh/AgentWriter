
import abc
from typing import Any, Dict, Optional

class SkillError(Exception):
    """Custom exception for Skill failures."""
    pass

class BaseSkill(abc.ABC):
    """
    Abstract Base Class for all Skills.
    A Skill is an atomic capability that performs a specific task.
    """
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description

    def validate_input(self, context: Dict[str, Any]) -> bool:
        """
        Override this to validate input context before execution.
        Returns True if valid, raises SkillError or returns False if invalid.
        """
        return True

    @abc.abstractmethod
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Core logic of the skill.
        Args:
            context: A dictionary containing all available data.
        Returns:
            A dictionary of results to be merged back into the context.
        """
        pass

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Wrapper method to handle validation, execution, and error logging.
        """
        print(f"--- [Skill] Running: {self.name} ---")
        
        if not self.validate_input(context):
            raise SkillError(f"Input validation failed for skill: {self.name}")

        try:
            result = self.execute(context)
            return result
        except Exception as e:
            print(f"[Skill Error] {self.name} failed: {e}")
            raise SkillError(f"Execution failed for skill {self.name}: {e}")
