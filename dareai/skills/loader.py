from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import List, Optional

from .models import SkillInfo
from .validator import SkillValidator


class SkillLoader:
    """Loads skills from various sources."""
    
    def __init__(self, skills_dir: Path) -> None:
        """Initialize the SkillLoader.
        
        Args:
            skills_dir: Directory where skills are stored
        """
        self.skills_dir = skills_dir
        self.validator = SkillValidator()
        
    def load_skill(self, skill_path: Path) -> Optional[SkillInfo]:
        """Load a skill from a directory.
        
        Args:
            skill_path: Path to the skill directory
            
        Returns:
            SkillInfo object if successful, None otherwise
        """
        # Validate the skill first
        is_valid, errors = self.validator.validate(skill_path)
        if not is_valid:
            return None
            
        # Load skill metadata
        metadata_file = skill_path / "skill.json"
        if not metadata_file.exists():
            return None
            
        try:
            with open(metadata_file, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
        except (json.JSONDecodeError, IOError):
            return None
            
        # Create SkillInfo object
        skill = SkillInfo.from_dict(metadata)
        skill.path = skill_path
        
        return skill
        
    def load_builtin_skills(self, builtin_path: Path) -> List[SkillInfo]:
        """Load built-in skills from a directory.
        
        Args:
            builtin_path: Path to the built-in skills directory
            
        Returns:
            List of loaded built-in SkillInfo objects
        """
        skills = []
        if not builtin_path.exists():
            return skills
            
        # Each subdirectory in builtin_path is a skill
        for skill_dir in builtin_path.iterdir():
            if skill_dir.is_dir():
                skill = self.load_skill(skill_dir)
                if skill:
                    # Mark as built-in
                    skill.builtin = True
                    skills.append(skill)
                    
        return skills
        
    def load_user_skills(self) -> List[SkillInfo]:
        """Load all user-installed skills.
        
        Returns:
            List of loaded SkillInfo objects
        """
        skills = []
        if not self.skills_dir.exists():
            return skills
            
        # Each subdirectory in skills_dir is a skill
        for skill_dir in self.skills_dir.iterdir():
            if skill_dir.is_dir():
                skill = self.load_skill(skill_dir)
                if skill:
                    skills.append(skill)
                    
        return skills
        
    def skill_exists(self, skill_name: str) -> bool:
        """Check if a skill exists in the user skills directory.
        
        Args:
            skill_name: Name of the skill to check
            
        Returns:
            True if the skill exists, False otherwise
        """
        skill_dir = self.skills_dir / skill_name
        return skill_dir.exists() and skill_dir.is_dir()
