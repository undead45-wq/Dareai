from __future__ import annotations

import json
import logging
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Set

from .registry import SkillRegistry
from .loader import SkillLoader
from .installer import SkillInstaller
from .validator import SkillValidator

logger = logging.getLogger(__name__)


class SkillManager:
    """Manages the lifecycle of skills in the DareCode AI system."""

    def __init__(self, skills_dir: Optional[Path] = None) -> None:
        """Initialize the SkillManager.
        
        Args:
            skills_dir: Directory where skills are stored. If None, uses default location.
        """
        self.skills_dir = skills_dir or Path.home() / ".dareai" / "skills"
        self.skills_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize components
        self.registry = SkillRegistry()
        self.loader = SkillLoader(self.skills_dir)
        self.installer = SkillInstaller(self.skills_dir)
        self.validator = SkillValidator()
        
        # Load built-in skills
        self._load_builtin_skills()
        
        # Load user-installed skills
        self._load_user_skills()
        
    def _load_builtin_skills(self) -> None:
        """Load built-in skills from the package."""
        builtin_path = Path(__file__).parent / "builtin"
        if builtin_path.exists():
            skills = self.loader.load_builtin_skills(builtin_path)
            for skill in skills:
                self.registry.register_skill(skill)
                
    def _load_user_skills(self) -> None:
        """Load user-installed skills from the skills directory."""
        skills = self.loader.load_user_skills()
        for skill in skills:
            self.registry.register_skill(skill)
            
    def install_skill(self, skill_source: str, name: Optional[str] = None) -> bool:
        """Install a skill from a local path, URL, or git repository.
        
        Args:
            skill_source: Path to skill directory, URL, or git repo
            name: Optional custom name for the skill
            
        Returns:
            True if installation was successful, False otherwise
        """
        try:
            success = self.installer.install(skill_source, name)
            if success:
                # After installation, load the skill and add it to registry
                # Determine the skill name (use custom name if provided, otherwise we need to get it from the installed skill)
                # For now, we'll reload all user skills to pick up the newly installed one
                self._load_user_skills()
            return success
        except Exception as e:
            logger.error(f"Failed to install skill: {e}")
            return False
            
    def remove_skill(self, skill_name: str) -> bool:
        """Remove an installed skill.
        
        Args:
            skill_name: Name of the skill to remove
            
        Returns:
            True if removal was successful, False otherwise
        """
        try:
            success = self.installer.remove(skill_name)
            if success:
                # Remove from registry
                self.registry.unregister_skill(skill_name)
            return success
        except Exception as e:
            logger.error(f"Failed to remove skill '{skill_name}': {e}")
            return False
            
    def enable_skill(self, skill_name: str) -> bool:
        """Enable a skill for use.
        
        Args:
            skill_name: Name of the skill to enable
            
        Returns:
            True if enabling was successful, False otherwise
        """
        skill = self.registry.get_skill(skill_name)
        if not skill:
            logger.error(f"Skill '{skill_name}' not found")
            return False
            
        try:
            skill.enabled = True
            self.registry.update_skill(skill)
            logger.info(f"Enabled skill: {skill_name}")
            return True
        except Exception as e:
            logger.error(f"Failed to enable skill '{skill_name}': {e}")
            return False
            
    def disable_skill(self, skill_name: str) -> bool:
        """Disable a skill.
        
        Args:
            skill_name: Name of the skill to disable
            
        Returns:
            True if disabling was successful, False otherwise
        """
        skill = self.registry.get_skill(skill_name)
        if not skill:
            logger.error(f"Skill '{skill_name}' not found")
            return False
            
        try:
            skill.enabled = False
            self.registry.update_skill(skill)
            logger.info(f"Disabled skill: {skill_name}")
            return True
        except Exception as e:
            logger.error(f"Failed to disable skill '{skill_name}': {e}")
            return False
            
    def update_skill(self, skill_name: str) -> bool:
        """Update an installed skill to the latest version.
        
        Args:
            skill_name: Name of the skill to update
            
        Returns:
            True if update was successful, False otherwise
        """
        try:
            return self.installer.update(skill_name)
        except Exception as e:
            logger.error(f"Failed to update skill '{skill_name}': {e}")
            return False
            
    def list_skills(self, enabled_only: bool = False) -> List[dict]:
        """List all available skills.
        
        Args:
            enabled_only: If True, only return enabled skills
            
        Returns:
            List of skill information dictionaries
        """
        skills = self.registry.get_all_skills()
        if enabled_only:
            skills = [s for s in skills if s.enabled]
        return [skill.to_dict() for skill in skills]
        
    def search_skills(self, query: str) -> List[dict]:
        """Search for skills by name, description, or tags.
        
        Args:
            query: Search query string
            
        Returns:
            List of matching skill information dictionaries
        """
        skills = self.registry.search_skills(query)
        return [skill.to_dict() for skill in skills]
        
    def validate_skill(self, skill_path: Path) -> tuple[bool, List[str]]:
        """Validate a skill directory.
        
        Args:
            skill_path: Path to the skill directory to validate
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        return self.validator.validate(skill_path)
        
    def get_skill(self, skill_name: str) -> Optional[dict]:
        """Get a specific skill by name.
        
        Args:
            skill_name: Name of the skill to retrieve
            
        Returns:
            Skill information dictionary or None if not found
        """
        skill = self.registry.get_skill(skill_name)
        return skill.to_dict() if skill else None
        
    def export_skill(self, skill_name: str, export_path: Path) -> bool:
        """Export a skill to a directory or archive.
        
        Args:
            skill_name: Name of the skill to export
            export_path: Path where the skill should be exported
            
        Returns:
            True if export was successful, False otherwise
        """
        try:
            return self.installer.export(skill_name, export_path)
        except Exception as e:
            logger.error(f"Failed to export skill '{skill_name}': {e}")
            return False
            
    def import_skill(self, import_path: Path) -> bool:
        """Import a skill from a directory or archive.
        
        Args:
            import_path: Path to the skill directory or archive to import
            
        Returns:
            True if import was successful, False otherwise
        """
        try:
            success = self.installer.import_skill(import_path)
            if success:
                # Reload user skills to pick up the newly imported one
                self._load_user_skills()
            return success
        except Exception as e:
            logger.error(f"Failed to import skill from '{import_path}': {e}")
            return False


# Global skill manager instance
_skill_manager: Optional[SkillManager] = None


def get_skill_manager() -> SkillManager:
    """Get the global skill manager instance.
    
    Returns:
        The global SkillManager instance
    """
    global _skill_manager
    if _skill_manager is None:
        _skill_manager = SkillManager()
    return _skill_manager


def initialize_skill_manager(skills_dir: Optional[Path] = None) -> SkillManager:
    """Initialize the global skill manager.
    
    Args:
        skills_dir: Optional custom skills directory
        
    Returns:
        The initialized SkillManager instance
    """
    global _skill_manager
    _skill_manager = SkillManager(skills_dir)
    return _skill_manager
