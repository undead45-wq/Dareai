from __future__ import annotations

import json
import shutil
import zipfile
import subprocess
import tempfile
import os
from pathlib import Path
from typing import Optional, Tuple

from .loader import SkillLoader
from .models import SkillInfo
from .validator import SkillValidator


class SkillInstaller:
    """Handles installation, removal, and management of skills."""
    
    def __init__(self, skills_dir: Path) -> None:
        """Initialize the SkillInstaller.
        
        Args:
            skills_dir: Directory where skills are installed
        """
        self.skills_dir = skills_dir
        self.loader = SkillLoader(skills_dir)
        self.validator = SkillValidator()
        
        # Ensure skills directory exists
        self.skills_dir.mkdir(parents=True, exist_ok=True)
        
    def install(self, skill_source: str, name: Optional[str] = None) -> bool:
        """Install a skill from a local path, URL, or git repository.
        
        Args:
            skill_source: Path to skill directory, URL, or git repo
            name: Optional custom name for the skill
            
        Returns:
            True if installation was successful, False otherwise
        """
        # Handle different source types
        if skill_source.startswith(('http://', 'https://')):
            # URL - could be a direct link to a zip file or git repo
            return self._install_from_url(skill_source, name)
        elif skill_source.startswith('git://') or skill_source.endswith('.git'):
            # Git repository
            return self._install_from_git(skill_source, name)
        else:
            # Local path
            return self._install_from_path(Path(skill_source), name)
            
    def _install_from_path(self, skill_path: Path, name: Optional[str] = None) -> bool:
        """Install a skill from a local directory.
        
        Args:
            skill_path: Path to the skill directory
            name: Optional custom name for the skill
            
        Returns:
            True if installation was successful, False otherwise
        """
        # Validate the skill before installation
        is_valid, errors = self.validator.validate(skill_path)
        if not is_valid:
            return False
            
        # Load the skill to get its name
        skill = self.loader.load_skill(skill_path)
        if not skill:
            return False
            
        # Use custom name if provided, otherwise use the skill's name
        skill_name = name if name is not None else skill.name
        
        # Check if skill already installed
        target_dir = self.skills_dir / skill_name
        if target_dir.exists():
            # Skill already installed, we could overwrite or return False
            # For now, we'll return False to prevent overwriting
            return False
            
        # Copy the skill to the skills directory
        try:
            shutil.copytree(skill_path, target_dir)
            return True
        except Exception:
            return False
            
    def _install_from_url(self, url: str, name: Optional[str] = None) -> bool:
        """Install a skill from a URL.
        
        Args:
            url: URL to the skill (should point to a zip file)
            name: Optional custom name for the skill
            
        Returns:
            True if installation was successful, False otherwise
        """
        # Download the zip file to a temporary location
        import urllib.request
        
        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_path = Path(temp_dir)
                zip_path = temp_path / "skill.zip"
                
                # Download the file
                urllib.request.urlretrieve(url, zip_path)
                
                # Install from the archive
                return self.install_skill_from_archive(zip_path, name)
        except Exception:
            return False
            
    def _install_from_git(self, repo_url: str, name: Optional[str] = None) -> bool:
        """Install a skill from a git repository.
        
        Args:
            repo_url: URL of the git repository
            name: Optional custom name for the skill
            
        Returns:
            True if installation was successful, False otherwise
        """
        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_path = Path(temp_dir)
                
                # Clone the repository
                subprocess.run(
                    ["git", "clone", repo_url, str(temp_path)],
                    check=True,
                    capture_output=True
                )
                
                # Install from the cloned directory
                return self._install_from_path(temp_path, name)
        except Exception:
            return False
            
    def install_skill_from_archive(self, archive_path: Path, name: Optional[str] = None) -> bool:
        """Install a skill from a ZIP archive.
        
        Args:
            archive_path: Path to the ZIP archive containing the skill
            name: Optional custom name for the skill
            
        Returns:
            True if installation was successful, False otherwise
        """
        # Extract to a temporary directory
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            try:
                with zipfile.ZipFile(archive_path, 'r') as zip_ref:
                    zip_ref.extractall(temp_path)
                    
                # Find the skill directory (should be the top-level directory in the archive)
                # Assume the archive contains a single directory which is the skill
                extracted_items = list(temp_path.iterdir())
                if len(extracted_items) == 1 and extracted_items[0].is_dir():
                    skill_path = extracted_items[0]
                    return self._install_from_path(skill_path, name)
                else:
                    # Archive contains multiple items or files at root - not a valid skill package
                    return False
            except Exception:
                return False
                
    def remove_skill(self, skill_name: str) -> bool:
        """Remove an installed skill.
        
        Args:
            skill_name: Name of the skill to remove
            
        Returns:
            True if removal was successful, False otherwise
        """
        skill_dir = self.skills_dir / skill_name
        if not skill_dir.exists():
            return False
            
        try:
            shutil.rmtree(skill_dir)
            return True
        except Exception:
            return False
            
    def update_skill(self, skill_name: str, source_path: Path) -> bool:
        """Update an installed skill.
        
        Args:
            skill_name: Name of the skill to update
            source_path: Path to the new version of the skill
            
        Returns:
            True if update was successful, False otherwise
        """
        # Remove the existing skill
        if not self.remove_skill(skill_name):
            return False
            
        # Install the new version
        return self._install_from_path(source_path, skill_name)
        
    def enable_skill(self, skill_name: str) -> bool:
        """Enable a skill.
        
        Args:
            skill_name: Name of the skill to enable
            
        Returns:
            True if the skill was enabled, False otherwise
        """
        # This would typically involve updating the skill's metadata
        # For now, we'll just return True as the actual enabling/disabling
        # is handled by the skill manager/registry
        skill_dir = self.skills_dir / skill_name
        if not skill_dir.exists():
            return False
            
        # In a full implementation, we would update skill.json to set enabled=True
        return True
        
    def disable_skill(self, skill_name: str) -> bool:
        """Disable a skill.
        
        Args:
            skill_name: Name of the skill to disable
            
        Returns:
            True if the skill was disabled, False otherwise
        """
        # Similar to enable_skill, this would update metadata
        skill_dir = self.skills_dir / skill_name
        if not skill_dir.exists():
            return False
            
        return True
        
    def export_skill(self, skill_name: str, export_path: Path) -> bool:
        """Export a skill to a directory or archive.
        
        Args:
            skill_name: Name of the skill to export
            export_path: Path where the skill should be exported
            
        Returns:
            True if export was successful, False otherwise
        """
        skill_dir = self.skills_dir / skill_name
        if not skill_dir.exists():
            return False
            
        try:
            # If export_path is a directory, put the skill inside it
            # If export_path doesn't have a suffix, treat it as directory name
            if export_path.suffix == '':
                # Treat as directory path
                target_dir = export_path / skill_name
                shutil.copytree(skill_dir, target_dir)
            else:
                # Treat as file path (for zip archives)
                if export_path.suffix == '.zip':
                    with zipfile.ZipFile(export_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                        for file_path in skill_dir.rglob('*'):
                            if file_path.is_file():
                                arcname = file_path.relative_to(skill_dir)
                                zipf.write(file_path, arcname)
                else:
                    # Default to directory export
                    target_dir = export_path / skill_name
                    shutil.copytree(skill_dir, target_dir)
            return True
        except Exception:
            return False
            
    def import_skill(self, import_path: Path) -> bool:
        """Import a skill from a directory or archive.
        
        Args:
            import_path: Path to the skill directory or archive to import
            
        Returns:
            True if import was successful, False otherwise
        """
        if not import_path.exists():
            return False
            
        if import_path.is_dir():
            return self._install_from_path(import_path)
        elif import_path.is_file() and import_path.suffix == '.zip':
            return self.install_skill_from_archive(import_path)
        else:
            return False
