from __future__ import annotations

import json
import re
from pathlib import Path
from typing import List, Tuple


class SkillValidator:
    """Validates skills for correctness and security."""
    
    def __init__(self) -> None:
        """Initialize the SkillValidator."""
        # Required fields in skill.json
        self.required_fields = {
            "name": str,
            "version": str,
            "description": str,
            "author": str,
        }
        
        # Optional fields with their expected types
        self.optional_fields = {
            "category": str,
            "dependencies": list,
            "maintainers": list,
            "license": str,
            "homepage": str,
            "repository": str,
            "keywords": list,
            "min_dareai_version": str,
        }
        
    def validate(self, skill_path: Path) -> Tuple[bool, List[str]]:
        """Validate a skill directory.
        
        Args:
            skill_path: Path to the skill directory to validate
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Check if path exists and is a directory
        if not skill_path.exists():
            errors.append(f"Skill path does not exist: {skill_path}")
            return False, errors
            
        if not skill_path.is_dir():
            errors.append(f"Skill path is not a directory: {skill_path}")
            return False, errors
            
        # Check for skill.json
        skill_json_path = skill_path / "skill.json"
        if not skill_json_path.exists():
            errors.append("Missing skill.json file")
            return False, errors
            
        # Validate skill.json
        json_errors = self._validate_skill_json(skill_json_path)
        errors.extend(json_errors)
        
        if json_errors:
            # If JSON is invalid, don't continue with other validations
            return False, errors
            
        # Check for required directories (at least one of these should exist)
        required_dirs = ["prompt.md", "rules.md"]
        has_required_file = False
        for req_file in required_dirs:
            if (skill_path / req_file).exists():
                has_required_file = True
                break
                
        if not has_required_file:
            errors.append("Skill must contain at least one of: prompt.md, rules.md")
            
        # Security validations
        security_errors = self._validate_security(skill_path)
        errors.extend(security_errors)
        
        return len(errors) == 0, errors
        
    def _validate_skill_json(self, skill_json_path: Path) -> List[str]:
        """Validate the skill.json file.
        
        Args:
            skill_json_path: Path to the skill.json file
            
        Returns:
            List of validation errors
        """
        errors = []
        
        try:
            with open(skill_json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            errors.append(f"Invalid JSON in skill.json: {e}")
            return errors
        except IOError as e:
            errors.append(f"Cannot read skill.json: {e}")
            return errors
            
        # Check required fields
        for field, expected_type in self.required_fields.items():
            if field not in data:
                errors.append(f"Missing required field: {field}")
            elif not isinstance(data[field], expected_type):
                errors.append(f"Field '{field}' must be of type {expected_type.__name__}")
                
        # Check optional fields
        for field, expected_type in self.optional_fields.items():
            if field in data and not isinstance(data[field], expected_type):
                errors.append(f"Field '{field}' must be of type {expected_type.__name__}")
                
        # Validate version format (semantic versioning)
        if "version" in data:
            version_pattern = r'^\d+\.\d+\.\d+(?:-[\w\d\-\.]+)?(?:\+[\w\d\-\.]+)?$'
            if not re.match(version_pattern, data["version"]):
                errors.append("Version must follow semantic versioning (e.g., 1.0.0)")
                
        # Validate name format (alphanumeric, hyphens, underscores)
        if "name" in data:
            name_pattern = r'^[a-zA-Z0-9_-]+$'
            if not re.match(name_pattern, data["name"]):
                errors.append("Name can only contain letters, numbers, hyphens, and underscores")
                
        return errors
        
    def _validate_security(self, skill_path: Path) -> List[str]:
        """Perform security validations on a skill.
        
        Args:
            skill_path: Path to the skill directory
            
        Returns:
            List of security-related validation errors
        """
        errors = []
        
        # Check for potentially dangerous files
        dangerous_extensions = {'.py', '.sh', '.bat', '.exe', '.dll', '.so'}
        dangerous_files = []
        
        for file_path in skill_path.rglob('*'):
            if file_path.is_file():
                # Check file extension
                if file_path.suffix.lower() in dangerous_extensions:
                    dangerous_files.append(str(file_path.relative_to(skill_path)))
                    
        # Note: We don't automatically reject skills with Python/shell scripts
        # as they might be legitimate, but we warn about them
        # In a production system, these might be restricted or require explicit approval
        
        # Check for path traversal attempts in file names
        for file_path in skill_path.rglob('*'):
            if file_path.is_file():
                relative_path = str(file_path.relative_to(skill_path))
                if '..' in relative_path or '/../' in relative_path or '\\..\\' in relative_path:
                    errors.append(f"Path traversal attempt detected in filename: {relative_path}")
                    
        # Check symlinks (could point outside the skill directory)
        for file_path in skill_path.rglob('*'):
            if file_path.is_symlink():
                try:
                    target = file_path.resolve()
                    if not str(target).startswith(str(skill_path.resolve())):
                        errors.append(f"Symbolic link points outside skill directory: {file_path}")
                except (OSError, RuntimeError):
                    # If we can't resolve the symlink, treat it as suspicious
                    errors.append(f"Cannot resolve symbolic link: {file_path}")
                    
        return errors
