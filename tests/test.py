import asyncio
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.conditions import TextMentionTermination
from autogen_agentchat.ui import Console
from src.config import get_model_client
from src.tools import search_arxiv_tool

async def simple_test():
    """
    Conservative test with minimal token usage
    """
    print("=" * 70)
    print("   SIMPLE TEST - Token-Optimized Research")
    print("=" * 70)

    # Use only smart model for both (70B has same limits but better quality)
    model = get_model_client(model_type="smart")
    
    # Simple researcher - no reflection
    researcher = AssistantAgent(
        name="Researcher",
        model_client=model,
        system_message="Search arXiv for papers. Make ONE search with max 3 papers. Be brief.",
        tools=[search_arxiv_tool],
        reflect_on_tool_use=False,
    )
    
    # Simple critic - just summarize
    critic = AssistantAgent(
        name="Critic",
        model_client=model,
        system_message="Review papers briefly. Write 3-sentence summary. End with TERMINATE.",
    )
    
    # Simple task
    task = "Find 2 recent papers on LLMs in supply chain. Keep it brief."
    
    print(f"\nTask: {task}\n")
    print("-" * 70)
    
    # Conservative team
    termination = TextMentionTermination("TERMINATE")
    team = RoundRobinGroupChat(
        participants=[researcher, critic],
        termination_condition=termination,
        max_turns=4,  # Just 2 cycles
    )
    
    try:
        result = await Console(team.run_stream(task=task))
        print("\n" + "=" * 70)
        print("✅ Test Successful!")
        print("=" * 70)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Check your GROQ_API_KEY in .env")
        print("2. Verify you haven't hit rate limits")
        print("3. Try: export MODEL_FAST=llama-3.3-70b-versatile")
    finally:
        await model.close()

if __name__ == "__main__":
    asyncio.run(simple_test())