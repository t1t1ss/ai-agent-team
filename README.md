# ai-agent-team

A tiny, hackable "AI advisory board" for solo entrepreneurs and small businesses.

Ask one question, get answers from a team of specialized agents (product, design, tech, legal, business) running in parallel, plus a synthesis with a recommended next step.

Built with the [Anthropic API](https://docs.claude.com). One Python file, agents are plain Markdown.

## Why

When you run a business alone, you don't have a team to challenge your ideas. This project gives you a quick multi-angle review of any decision, and lets you write your own agents in a few lines of Markdown.

## Install

```bash
git clone https://github.com/<your-username>/ai-agent-team.git
cd ai-agent-team
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your_key_here
```

## Usage

```bash
# Ask the whole team
python team.py "Should I add online booking to my shop?"

# Ask only some agents
python team.py --agents product,tech "How should I structure the MVP?"

# Save the report
python team.py "Pricing for a local SaaS?" --out report.md

# List agents
python team.py --list
```

Agents answer in the language of your question.

## Add your own agent

Create a file in `agents/`, for example `agents/marketing.md`:

```markdown
You are the Marketing advisor of a small business's AI team.
Focus: positioning, channels, content, local visibility.
Be direct and concrete. Keep it under 250 words.
```

It's picked up automatically. The file name is the agent name.

## Configuration

| Variable | Default | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | (required) | Your API key |
| `AGENT_TEAM_MODEL` | `claude-sonnet-5-5` | Model used by every agent |
| `AGENT_TEAM_MAX_TOKENS` | `1200` | Max tokens per answer |

## Roadmap

- [ ] Agents that can reply to each other (debate round)
- [ ] Project memory (context file shared by all agents)
- [ ] Simple web interface
- [ ] French-language agent pack

Contributions welcome: open an issue or a pull request.

## Disclaimer

The legal and business agents give general information, not professional advice. Verify anything important with a qualified professional.

## License

MIT
