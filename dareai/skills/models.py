from __future__ import annotations

import json
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional


class SkillStatus(str, Enum):
    """Status of a skill."""
    ENABLED = "enabled"
    DISABLED = "disabled"
    BROKEN = "broken"


class SkillInfo:
    """Information about a skill."""
    
    def __init__(
        self,
        name: str,
        version: str,
        description: str,
        author: str,
        **kwargs: Any
    ) -> None:
        """Initialize a SkillInfo.
        
        Args:
            name: Name of the skill
            version: Version of the skill (semantic versioning)
            description: Description of what the skill does
            author: Author of the skill
            **kwargs: Additional attributes
        """
        self.name = name
        self.version = version
        self.description = description
        self.author = author
        
        # Optional fields with defaults
        self.category: str = kwargs.get("category", "general")
        self.dependencies: List[str] = kwargs.get("dependencies", [])
        self.maintainers: List[str] = kwargs.get("maintainers", [])
        self.license: str = kwargs.get("license", "MIT")
        self.homepage: Optional[str] = kwargs.get("homepage")
        self.repository: Optional[str] = kwargs.get("repository")
        self.keywords: List[str] = kwargs.get("keywords", [])
        self.min_dareai_version: str = kwargs.get("min_dareai_version", "0.1.0")
        
        # Internal state
        self.enabled: bool = kwargs.get("enabled", False)
        self.builtin: bool = kwargs.get("builtin", False)
        self.path: Optional[Path] = kwargs.get("path")
        self.status: SkillStatus = SkillStatus.ENABLED if self.enabled else SkillStatus.DISABLED
        self.installed_at: Optional[datetime] = kwargs.get("installed_at")
        self.updated_at: Optional[datetime] = kwargs.get("updated_at")
        
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SkillInfo":
        """Create a SkillInfo from a dictionary.
        
        Args:
            data: Dictionary containing skill information
            
        Returns:
            A new SkillInfo instance
        """
        # Extract known fields
        known_fields = {
            "name", "version", "description", "author", "category", 
            "dependencies", "maintainers", "license", "homepage", 
            "repository", "keywords", "min_dareai_version", "enabled", 
            "builtin", "path", "status", "installed_at", "updated_at"
        }
        
        # Separate known and unknown fields
        known_data = {k: v for k, v in data.items() if k in known_fields}
        unknown_data = {k: v for k, v in data.items() if k not in known_fields}
        
        # Create instance with known fields
        skill = cls(**known_data)
        
        # Set any additional attributes
        for key, value in unknown_data.items():
            setattr(skill, key, value)
            
        return skill
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert the SkillInfo to a dictionary.
        
        Returns:
            Dictionary representation of the skill
        """
        data: Dict[str, Any] = {
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "author": self.author,
            "category": self.category,
            "dependencies": self.dependencies,
            "maintainers": self.maintainers,
            "license": self.license,
            "homepage": self.homepage,
            "repository": self.repository,
            "keywords": self.keywords,
            "min_dareai_version": self.min_dareai_version,
            "enabled": self.enabled,
            "builtin": self.builtin,
            "status": self.status.value,
        }
        
        # Add path if available
        if self.path:
            data["path"] = str(self.path)
            
        # Add timestamps if available
        if self.installed_at:
            data["installed_at"] = self.isoformat()
        if self.updated_at:
            data["updated_at"] = self.updated_at.isoformat()
            
        return data
        
    def enable(self) -> None:
        """Enable the skill."""
        self.enabled = True
        self.status = SkillStatus.ENABLED
        
    def disable(self) -> None:
        """Disable the skill."""
        self.enabled = False
        self.status = SkillStatus.DISABLED
        
    def mark_broken(self, reason: str = "") -> None:
        """Mark the skill as broken.
        
        Args:
            reason: Reason why the skill is broken
        """
        self.status = SkillStatus.BROKEN
        # In a full implementation, we might store the reason
        
    def is_compatible_with(self, dareai_version: str) -> bool:
        """Check if the skill is compatible with a given DareAI version.
        
        Args:
            dareai_version: The DareAI version to check against
            
        Returns:
            True if compatible, False otherwise
        """
        # Simple version comparison - in a real implementation, 
        # we would use proper semantic version comparison
        if not self.min_dareai_version:
            return True
            
        # For now, we'll do a simple string comparison
        # A proper implementation would parse semantic versions
        return dareai_version >= self.min_dareai_version
        
    def __str__(self) -> str:
        """String representation of the skill.
        
        Returns:
            String representation
        """
        return f"{self.name} v{self.version} by {self.author}"
        
    def __repr__(self) -> str:
        """Detailed string representation of the skill.
        
        Returns:
            Detailed string representation
        """
        return (f"SkillInfo(name='{self.name}', version='{self.version}', "
                f"author='{self.author}', enabled={self.enabled})")
