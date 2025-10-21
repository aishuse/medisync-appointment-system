# mcp.py
from typing import Dict, Any, Callable

class Agent:
    def __init__(self, name):
        self.name = name

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError()

class Graph:
    def __init__(self):
        self.agents = {}

    def add_agent(self, agent: Agent):
        self.agents[agent.name] = agent

    def run_agent(self, name: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        if name not in self.agents:
            raise ValueError(f"Agent {name} not found")
        return self.agents[name].run(payload)
