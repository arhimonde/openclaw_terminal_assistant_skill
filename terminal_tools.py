import subprocess
import json
import logging
import re

logger = logging.getLogger(__name__)

class BashExecutor:
    def is_command_safe(self, command):
        """
        Validates the incoming bash command against a strict blacklist of destructive,
        administrative, or file-overwriting commands to maintain system integrity.
        """
        blacklist = ['rm', 'sudo', 'su', 'mkfs', 'reboot', 'shutdown', 'chmod', 'chown', 'dd']
        
        # 1. Check the raw string for piping or output redirection operators
        for operator in ['>', '>>', '|']:
            if operator in command:
                return False
                
        # 2. Check for exact blacklisted words using regex word boundaries 
        # This prevents blocking safe words that contain 'rm' (like 'format')
        # while properly catching '/bin/rm' or 'rm -rf'
        for word in blacklist:
            if re.search(rf'\b{word}\b', command):
                return False
                
        return True

    def run_command(self, command, timeout_seconds=10):
        """
        Executes a bash command on the host system safely.
        Captures stdout, stderr, and returncode securely, while enforcing a timeout limit.
        """
        # CRITICAL: Sandbox Validation
        if not self.is_command_safe(command):
            return json.dumps({
                "error": "Command blocked by security sandbox. Destructive or administrative commands are not allowed."
            })
            
        try:
            # Run the command securely with a timeout
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout_seconds
            )
            
            # Return full diagnostic output for the LLM to analyze
            output = {
                "success": True,
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr
            }
            return json.dumps(output)
            
        except subprocess.TimeoutExpired:
            # Gracefully handle hanging commands (e.g., interactive prompts, infinite loops)
            return json.dumps({
                "success": False,
                "error": f"TIMEOUT: The command took longer than {timeout_seconds} seconds and was killed by the system."
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": f"SYSTEM ERROR: Failed to execute the command: {str(e)}"
            })
