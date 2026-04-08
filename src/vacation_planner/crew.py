import os
from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent

bedrock_llm = LLM(model=os.getenv("MODEL", ""))
@CrewBase
class VacationPlanner():
    """VacationPlanner crew"""

    agents: list[BaseAgent]
    tasks: list[Task]

    # ── Agents ──────────────────────────────────────────────────────────────

    @agent
    def Vacation_researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['Vacation_researcher'],  # type: ignore[index]

            llm=bedrock_llm,
            verbose=True
        )

    @agent
    def Food_and_Dining_Researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['Food_and_Dining_Researcher'],  # type: ignore[index]

            llm=bedrock_llm,
            verbose=True
        )

    @agent
    def Ittinary_Planner(self) -> Agent:
        return Agent(
            config=self.agents_config['Ittinary_Planner'],  # type: ignore[index]
            llm=bedrock_llm,
            verbose=True
        )

    @agent
    def Budget_and_Travel_Advisor(self) -> Agent:
        return Agent(
            config=self.agents_config['Budget_and_Travel_Advisor'],  # type: ignore[index]

            llm=bedrock_llm,
            verbose=True
        )

    # ── Tasks ────────────────────────────────────────────────────────────────

    @task
    def research_destinations_task(self) -> Task:
        return Task(
            config=self.tasks_config['research_destinations_task'],  # type: ignore[index]
        )

    @task
    def research_food_and_dining_task(self) -> Task:
        return Task(
            config=self.tasks_config['research_food_and_dining_task'],  # type: ignore[index]
        )

    @task
    def plan_itinerary_task(self) -> Task:
        return Task(
            config=self.tasks_config['plan_itinerary_task'],  # type: ignore[index]
        )

    @task
    def budget_and_logistics_task(self) -> Task:
        return Task(
            config=self.tasks_config['budget_and_logistics_task'],  # type: ignore[index]
        )

    # ── Crew ─────────────────────────────────────────────────────────────────

    @crew
    def crew(self) -> Crew:
        """Creates the VacationPlanner crew"""
        return Crew(
            agents=self.agents,   # Automatically populated by @agent decorators
            tasks=self.tasks,     # Automatically populated by @task decorators
            process=Process.sequential,
            verbose=True,
        )
