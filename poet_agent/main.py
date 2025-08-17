from agents import Agent, Runner, trace
from connection import config
import asyncio

# -------------------- Define Agents -------------------- #

poet_agent = Agent(
    name="Poet Agent",
    instructions="""
    You are a poet agent.
    Your role is to generate a two-stanza poem or process an input poem.
    The poem can be lyric (emotional), narrative (storytelling), or dramatic (performance).
    If no poem is given, generate a short two-stanza poem on emotions.
    """
)

lyric_analysis_agent = Agent(
    name="Lyric Analysis Agent",
    instructions="""
    You analyze lyric poetry focusing on emotions, feelings, and musicality.
    Provide insights about the poem's mood, use of rhythm, and personal voice.
    """
)

narrative_analysis_agent = Agent(
    name="Narrative Analysis Agent",
    instructions="""
    You analyze narrative poetry focusing on storytelling, characters, and plot structure.
    Provide insights about the poem's narrative arc, use of imagery, and symbolism.
    """
)

dramatic_analysis_agent = Agent(
    name="Dramatic Analysis Agent",
    instructions="""
    You analyze dramatic poetry focusing on performance, dialogue, and stagecraft.
    Provide insights about the poem's dramatic tension, use of language, and character development.
    """
)

# -------------------- Custom Parent Agent -------------------- #

class AgentOutput:
    def __init__(self, output):
        self.output = output

class CustomParentAgent(Agent):
    async def run(self, input, config):
        print("🔍 Step 1: Running Poet Agent...")
        poet_output = await poet_agent.run(input, config)
        
        if not poet_output or not poet_output.output:
            print("⚠️ Poet agent returned no output.")
            return AgentOutput(output="Poet Agent did not respond.")

        print("📝 Poet Output:", poet_output.output)

        poem_text = poet_output.output.lower()

        print("🔍 Step 2: Deciding which analysis agent to use...")
        if "dialogue" in poem_text or "voice" in poem_text or "stage" in poem_text:
            next_agent = dramatic_analysis_agent
        elif "story" in poem_text or "character" in poem_text or "event" in poem_text:
            next_agent = narrative_analysis_agent
        else:
            next_agent = lyric_analysis_agent

        print(f"🔁 Selected Agent: {next_agent.name}")

        final_output = await next_agent.run(poem_text, config)

        if not final_output or not final_output.output:
            print("⚠️ Analysis agent returned no output.")
            return AgentOutput(output="Analysis agent gave no response.")

        print("✅ Final Analysis Output:", final_output.output)

        return final_output

# -------------------- Parent Agent Config -------------------- #

parent_agent = CustomParentAgent(
    name="Parent Poet Orchestrator",
    instructions="""
    You orchestrate poetry tasks.
    First, delegate to the poet agent to generate a two-stanza poem.
    Then analyze the poem using the appropriate analysis agent based on the content.
    Use dramatic analysis for dialogue/stage poems.
    Use narrative analysis for storytelling.
    Use lyric analysis for emotional/musical poems.
    """,
    handoffs=[
        poet_agent,
        lyric_analysis_agent,
        narrative_analysis_agent,
        dramatic_analysis_agent
    ]
)

# -------------------- Main -------------------- #

async def main():
    with trace("Poetry Agent Flow"):
        poem_or_query = """
        The sun set in crimson fire,
        my heart aches with loose desire,

        In silent shadow, I remain,
        a whisper of love's sweet refrain.
        """

        runner = Runner()
        result = await runner.run(parent_agent, poem_or_query)

        if result:
            print("________ FINAL OUTPUT ________")
            print(result.final_output or "⚠️ No final output.")
            print("________ LAST AGENT ________")
            print(result.last_agent.name if result.last_agent else "⚠️ No last agent.")
        else:
            print("⚠️ Runner returned no result.")

if __name__ == "__main__":
    asyncio.run(main())
