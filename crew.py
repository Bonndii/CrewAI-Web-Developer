from crewai import Crew, Process

from family.agents import manager, architect, backend_developer, api_reviewer, frontend_developer
from family.tasks import task_plan, task_architecture, task_backend, task_api_contract, task_frontend

class Family:
    """Web-development multi-agent crew."""
    
    def crew(self) -> Crew:
        return Crew(
            agents=[
                manager,
                architect,
                backend_developer,
                api_reviewer,
                frontend_developer
            ],
            tasks=[
                task_plan,
                task_architecture,
                task_backend,
                task_api_contract,    
                task_frontend
            ],
            process=Process.sequential,
            verbose=True,
        )