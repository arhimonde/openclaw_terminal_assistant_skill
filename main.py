import uvicorn
import requests
import json
import logging
from fastapi import FastAPI
from pydantic import BaseModel
from terminal_tools import BashExecutor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="OpenClaw Terminal Assistant Skill")
bash_executor = BashExecutor()

class ExecuteBashRequest(BaseModel):
    command: str

@app.on_event("startup")
def register_with_openclaw():
    """
    Register the Terminal Assistant endpoint with the OpenClaw AI Gateway.
    """
    gateway_url = "http://127.0.0.1:18789/api/tools/register"
    base_skill_url = "http://127.0.0.1:5005"
    
    tool = {
        "name": "execute_bash_command",
        "description": "Executes a Bash command on the host system. Use this to compile code, run scripts, check logs, or fix git issues. If the returncode is not 0, read the stderr carefully. Explain to the user why the command failed, correct the syntax, and ask the user if they want you to run the corrected command.",
        "parameters": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "The exact bash command you want to execute."}
            },
            "required": ["command"]
        },
        "webhook_url": f"{base_skill_url}/api/execute_bash"
    }
    
    try:
        response = requests.post(gateway_url, json=tool, timeout=5)
        response.raise_for_status()
        logger.info(f"Successfully registered tool: {tool['name']}")
    except Exception as e:
        logger.error(f"Failed to register tool {tool['name']}: {e}")

@app.post("/api/execute_bash")
def api_execute_bash(req: ExecuteBashRequest):
    result = bash_executor.run_command(req.command)
    return json.loads(result)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5005)
