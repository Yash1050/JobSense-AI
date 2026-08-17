from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from tools.gmail_tool import GmailJobReaderTool

@CrewBase
class JobEmailAgentCrew:
    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    @agent
    def job_application_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config['job_application_analyst'],
            tools=[GmailJobReaderTool()],
            verbose=True
        )

    @task
    def analyze_job_emails(self) -> Task:
        return Task(
            config=self.tasks_config['analyze_job_emails']
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True
        )