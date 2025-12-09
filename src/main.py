import asyncio
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.conditions import TextMentionTermination
from autogen_agentchat.ui import Console
from src.config import get_model_client
from src.tools import search_arxiv_tool

async def main():

    # 1. Initialize Model Clients
    # Fast model for quick operations (Researcher)
    fast_model = get_model_client(model_type="fast")
    
    # Smart model for synthesis and analysis (Critic)
    smart_model = get_model_client(model_type="smart")
    
    # 2. Create Agents
    researcher = AssistantAgent(
        name="Researcher",
        model_client=fast_model,
        system_message="""You are a tenacious academic researcher.
        
        Your Role:
        - Search for academic papers using the search_arxiv tool
        - Break down complex topics into specific search queries
        - Provide comprehensive data to the Critic for analysis
        - Make 1-2 searches at a time to avoid token limits
        
        Workflow:
        1. Analyze the research request
        2. Formulate ONE focused search query
        3. Use search_arxiv tool with max_results=5
        4. Present findings to the Critic
        5. If Critic requests more data, perform ONE additional search
        
        IMPORTANT: Only make ONE search call per turn. Keep responses brief.
        Always call the search_arxiv tool - do not make up paper information.""",
        tools=[search_arxiv_tool],
        reflect_on_tool_use=False,  # Disable to save tokens
    )
    
    critic = AssistantAgent(
        name="Critic",
        model_client=smart_model,
        system_message="""You are a strict Principal Investigator and Senior Editor.
        
        Your Role:
        - Review papers found by the Researcher
        - Synthesize findings into cohesive narratives
        - Act as quality filter for research
        
        Workflow:
        1. Review abstracts provided by Researcher
        2. Check relevance - demand better queries if needed
        3. Identify gaps (e.g., "need experimental results")
        4. When sufficient data collected, write Research Report
        5. Report format: Markdown with Title, Executive Summary, Key Findings, and References
        6. End with "TERMINATE" when report is complete
        
        Be thorough and critical in your analysis.""",
    )
    
    # 3. Define Research Task
    task = """I need a comprehensive research report on 'The application of Large Language Models 
in supply chain optimization'. Focus on papers published in 2024 and 2025. 
The final output must be a synthesized report, not just a list of papers."""
    
    print(f"\nStarting Research Task:\n{task}\n")
    print("-" * 70)
    
    # 4. Create Team with Round Robin Chat
    # Termination condition: when "TERMINATE" appears in message
    termination = TextMentionTermination("TERMINATE")
    
    team = RoundRobinGroupChat(
        participants=[researcher, critic],
        termination_condition=termination,
        max_turns=12,  # Reduced to save tokens
    )
    
    # 5. Run the Research Task
    try:
        result = await Console(
            team.run_stream(task=task)
        )
        
        print("\n" + "=" * 70)
        print("Research Complete!")
        print("=" * 70)
        
    except Exception as e:
        print(f"\nError during research: {e}")
        raise
    finally:
        # Cleanup model clients
        await fast_model.close()
        await smart_model.close()

if __name__ == "__main__":
    asyncio.run(main())