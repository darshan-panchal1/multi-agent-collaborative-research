# Mars-Groq: Multi-Agent Research System (AutoGen v0.4)

## 🚀 Quick Start

### Prerequisites
- **Python 3.10 or higher** (Required for AutoGen v0.4)
- Groq API key (free at https://console.groq.com/keys)

### Installation

```bash
# Navigate to project directory
cd Multi-Agent-Collaborative-Research

# Create virtual environment (Python 3.10+)
python3.10 -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

Create `.env` file in project root:

```env
GROQ_API_KEY=gsk_your_actual_api_key_here

MODEL_FAST=llama-3.1-8b-instant
MODEL_SMART=llama-3.3-70b-versatile
```

### Run

```bash
python main.py
```

## 🔄 Key Changes from v0.2 to v0.4

### Package Changes
- ❌ **Old**: `pyautogen` (no longer maintained by Microsoft)
- ✅ **New**: `autogen-agentchat` + `autogen-ext`

### Architecture Changes

**v0.2 (Old):**
- Synchronous, blocking operations
- `UserProxyAgent` + `AssistantAgent` + `GroupChat`
- Manual function registration with `register_function()`
- Global configuration via `llm_config`

**v0.4 (New):**
- **Asynchronous** with `async/await`
- `AssistantAgent` with built-in tool support
- Tools passed directly to agents (no registration needed)
- Model clients as separate objects
- `RoundRobinGroupChat` / `SelectorGroupChat` for teams

## 🏗️ v0.4 Architecture

### Agents

1. **Researcher Agent (Fast Model - Llama 3.1 8B)**
   - Searches arXiv using `search_arxiv` tool
   - Formulates multiple queries
   - Provides raw data to Critic
   - Built-in tool execution (no proxy needed!)

2. **Critic Agent (Smart Model - Llama 3.3 70B)**
   - Reviews research quality
   - Synthesizes findings
   - Generates Markdown reports
   - Issues termination signal

### Team Structure

```python
RoundRobinGroupChat:
  - Participants: [Researcher, Critic]
  - Termination: TextMentionTermination("TERMINATE")
  - Max turns: 20
  - Streaming: Console UI with real-time updates
```

### Workflow

```
Task Input → RoundRobinGroupChat
                  ↓
         Researcher (searches)
                  ↓
         Critic (analyzes)
                  ↓
         Researcher (more searches if needed)
                  ↓
         Critic (final report + TERMINATE)
```

## 📦 File Structure

```
Multi-Agent-Collaborative-Research/
├── main.py              # Entry point with async workflow
├── config.py            # Model client configuration
├── tools.py             # arXiv search tool (Annotated types)
├── requirements.txt     # AutoGen v0.4 dependencies
├── .env                 # API keys (DO NOT COMMIT)
├── .gitignore          # Protects sensitive files
└── README.md           # This file
```

## 🔧 Key Features

### 1. Async/Await Throughout
All operations are asynchronous for better performance:
```python
async def main():
    result = await team.run_stream(task=task)
```

### 2. Direct Tool Integration
No more `register_function()` - tools go directly to agents:
```python
researcher = AssistantAgent(
    name="Researcher",
    tools=[search_arxiv_tool],  # Direct assignment!
)
```

### 3. Model Client Separation
Models are now separate client objects:
```python
fast_model = get_model_client(model_type="fast")
researcher = AssistantAgent(model_client=fast_model)
```

### 4. Streaming UI
Real-time console output:
```python
await Console(team.run_stream(task=task))
```

### 5. Type-Safe Tools
Tools use `Annotated` types for parameter descriptions:
```python
def search_arxiv(
    query: Annotated[str, "The search query"],
    max_results: Annotated[int, "Max papers"] = 5
) -> str:
```

## 🎯 Customization

### Change Research Topic
Edit `task` in `main.py`:
```python
task = "Your research question here"
```

### Adjust Models
Edit `.env`:
```env
MODEL_FAST=llama-3.1-70b-versatile  # Upgrade researcher
MODEL_SMART=llama-3.3-70b-versatile # Keep critic smart
```

Available Groq models:
- `llama-3.1-8b-instant` (fastest, cheapest)
- `llama-3.1-70b-versatile` (balanced)
- `llama-3.3-70b-versatile` (smartest, best quality)
- `mixtral-8x7b-32768` (long context)
- `gemma2-9b-it` (Google's model)

### Modify Team Behavior
Change from RoundRobin to Selector:
```python
from autogen_agentchat.teams import SelectorGroupChat

team = SelectorGroupChat(
    participants=[researcher, critic],
    model_client=smart_model,  # Model picks next speaker
    termination_condition=termination,
)
```

### Add More Agents
```python
data_analyst = AssistantAgent(
    name="DataAnalyst",
    model_client=smart_model,
    system_message="Analyze trends in the papers...",
)

team = RoundRobinGroupChat(
    participants=[researcher, data_analyst, critic],
    # ...
)
```

## 🐛 Troubleshooting

### "Python 3.10+ required"
```bash
python --version  # Check version
python3.10 -m venv venv  # Use specific version
```

### "No module named 'autogen_agentchat'"
```bash
pip install -U autogen-agentchat autogen-ext
```

### "GROQ_API_KEY not found"
Check `.env` file exists with:
```
GROQ_API_KEY=gsk_...
```

### Rate Limiting
Increase delay in `tools.py`:
```python
time.sleep(5)  # Was 2 seconds
```

### Task Never Terminates
- Reduce `max_turns` in `main.py`
- Ensure Critic's system message mentions "TERMINATE"
- Check termination condition matches output

## 📊 Expected Output

```
======================================================================
   Groq-Powered Multi-Agent Research System (Mars-Groq)
   AutoGen v0.4 | Dec 4, 2025 | Ahmedabad, IN
======================================================================

Starting Research Task:
I need a comprehensive research report on...
----------------------------------------------------------------------

[Streaming output shows:]
Researcher → Searching arXiv...
Researcher → Found 5 papers on "LLM supply chain"...
Critic → Reviewing papers... Need experimental results...
Researcher → Searching for "LLM logistics optimization experiments"...
Critic → Sufficient data. Generating report...

# Research Report: LLMs in Supply Chain Optimization
...
TERMINATE
```

## 🔐 Security

- `.gitignore` protects `.env` and API keys
- Never commit API keys to version control
- Use environment variables for all secrets

## 📚 AutoGen v0.4 Resources

- [Official Docs](https://microsoft.github.io/autogen/stable/)
- [Migration Guide](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/migration-guide.html)
- [GitHub Repository](https://github.com/microsoft/autogen)
- [Discord Community](https://aka.ms/autogen-discord)

## 🆕 What's New in v0.4?

1. **Async First**: Built on async/await for scalability
2. **Event-Driven**: Agent communication via messages
3. **Type Safety**: Full typing support throughout
4. **Streaming**: Real-time output and control
5. **State Management**: Save/load task progress
6. **Better Tools**: Simpler tool integration
7. **Modular**: Core, AgentChat, Extensions layers

## 🚀 Next Steps

1. Run the basic example
2. Modify the research topic
3. Add custom tools for your domain
4. Experiment with different team compositions
5. Try `SelectorGroupChat` for dynamic routing
6. Explore state persistence with `save_state()`

## 🤝 Contributing

To extend:
1. Create new tools in `tools.py` with `Annotated` types
2. Add agents with specialized roles
3. Try different team patterns (Swarm, Nested, etc.)
4. Share your improvements with the community!

---

**Note**: This system uses AutoGen **v0.4**, which is completely different from v0.2. If you see tutorials using `pyautogen`, they're outdated!