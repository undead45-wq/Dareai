from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Dict, List, Optional

from .models import SkillInfo


class SkillRegistry:
    """Registry for managing skills and their metadata."""
    
    def __init__(self) -> None:
        self._skills: Dict[str, SkillInfo] = {}
        self._lock = threading.RLock()
        
    def register_skill(self, skill: SkillInfo) -> None:
        """Register a skill in the registry.
        
        Args:
            skill: The skill to register
        """
        with self._lock:
            self._skills[skill.name] = skill
            
    def unregister_skill(self, skill_name: str) -> bool:
        """Unregister a skill from the registry.
        
        Args:
            skill_name: Name of the skill to unregister
            
        Returns:
            True if the skill was unregistered, False if not found
        """
        with self._lock:
            if skill_name in self._skills:
                del self._skills[skill_name]
                return True
            return False
            
    def get_skill(self, skill_name: str) -> Optional[SkillInfo]:
        """Get a skill by name.
        
        Args:
            skill_name: Name of the skill to retrieve
            
        Returns:
            The skill if found, None otherwise
        """
        with self._lock:
            return self._skills.get(skill_name)
            
    def get_all_skills(self) -> List[SkillInfo]:
        """Get all registered skills.
        
        Returns:
            List of all registered skills
        """
        with self._lock:
            return list(self._skills.values())
            
    def update_skill(self, skill: SkillInfo) -> bool:
        """Update an existing skill in the registry.
        
        Args:
            skill: The skill with updated information
            
        Returns:
            True if the skill was updated, False if not found
        """
        with self._lock:
            if skill.name in self._skills:
                self._skills[skill.name] = skill
                return True
            return False
            
    def search_skills(self, query: str) -> List[SkillInfo]:
        """Search for skills by name, description, or tags.
        
        Args:
            query: Search query string
            
        Returns:
            List of matching skills
        """
        query = query.lower()
        with self._lock:
            results = []
            for skill in self._skills.values():
                if (query in skill.name.lower() or 
                    query in skill.description.lower() or
                    any(query in tag.lower() for tag in skill.tags)):
                    results.append(skill)
            return results
            
    def get_skills_by_category(self, category: str) -> List[SkillInfo]:
        """Get all skills in a specific category.
        
        Args:
            category: The category to filter by
            
        Returns:
            List of skills in the specified category
        """
        with self._lock:
            return [skill for skill in self._skills.values() 
                   if skill.category.lower() == category.lower()]
            
    def get_enabled_skills(self) -> List[SkillInfo]:
        """Get all enabled skills.
        
        Returns:
            List of enabled skills
        """
        with self._lock:
            return [skill for skill in self._skills.values() if skill.enabled]
            
    def clear(self) -> None:
        """Clear all skills from the registry."""
        with self._lock:
            self._skills.clear()
            
    def __len__(self) -> int:
        """Get the number of registered skills.
        
        Returns:
            Number of registered skills
        """
        with self._lock:
            return len(self._skills)
            
    def __contains__(self, skill_name: str) -> bool:
        """Check if a skill is registered.
        
        Args:
            skill_name: Name of the skill to check
            
        Returns:
            True if the skill is registered, False otherwise
        """
        with self._lock:
            return skill_name in self._skills
