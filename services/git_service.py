import git
import tempfile
import os
import shutil
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class GitService:
    def __init__(self):
        self.temp_dirs = []
    
    def clone_repository(self, repo_url: str, branch: str = "main", target_path: Optional[str] = None) -> str:
        """
        Clone a Git repository to a temporary directory.
        
        Args:
            repo_url: URL of the Git repository
            branch: Branch to clone (default: main)
            target_path: Optional specific path to clone to
            
        Returns:
            Path to the cloned repository directory
        """
        try:
            if target_path:
                clone_path = target_path
            else:
                # Create a temporary directory
                clone_path = tempfile.mkdtemp(prefix="devops_agent_")
                self.temp_dirs.append(clone_path)
            
            logger.info(f"Cloning repository {repo_url} to {clone_path}")
            
            # Clone the repository
            repo = git.Repo.clone_from(repo_url, clone_path)
            
            # Checkout the specified branch
            if branch != "main" and branch in [ref.name for ref in repo.refs]:
                repo.git.checkout(branch)
                logger.info(f"Checked out branch: {branch}")
            elif branch != "main":
                logger.warning(f"Branch {branch} not found, using default branch")
            
            return clone_path
            
        except git.exc.GitCommandError as e:
            logger.error(f"Git command error: {e}")
            raise Exception(f"Failed to clone repository: {e}")
        except Exception as e:
            logger.error(f"Unexpected error during clone: {e}")
            raise Exception(f"Failed to clone repository: {e}")
    
    def cleanup_temp_dirs(self):
        """Clean up all temporary directories created by this service."""
        for temp_dir in self.temp_dirs:
            if os.path.exists(temp_dir):
                try:
                    shutil.rmtree(temp_dir)
                    logger.info(f"Cleaned up temporary directory: {temp_dir}")
                except Exception as e:
                    logger.warning(f"Failed to clean up {temp_dir}: {e}")
        self.temp_dirs.clear()
    
    def get_repo_info(self, repo_path: str) -> dict:
        """
        Get information about the repository.
        
        Args:
            repo_path: Path to the repository
            
        Returns:
            Dictionary with repository information
        """
        try:
            repo = git.Repo(repo_path)
            return {
                "active_branch": repo.active_branch.name,
                "remote_urls": [remote.url for remote in repo.remotes],
                "commit_count": len(list(repo.iter_commits())),
                "last_commit": repo.head.commit.hexsha[:8]
            }
        except Exception as e:
            logger.error(f"Failed to get repo info: {e}")
            return {}
