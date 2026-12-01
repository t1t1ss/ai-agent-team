#!/usr/bin/env python3
"""ai-agent-team — ask a question to a team of specialized AI agents.

Each agent is a Markdown file in ./agents (its system prompt).
Every agent answers in parallel, then a coordinator writes a synthesis.

Usage:
    python team.py "Should I add an online booking feature to my shop?"
    python team.py --agents product,tech "How should I structure the MVP?"
    python team.py --list
"""
import argparse
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

try:
    import anthropic
except ImportError:
    sys.exit("Missing dependency: pip install -r requirements.txt")

AGENTS_DIR = Path(__file__).parent / "agents"
MODEL = os.environ.get("AGENT_TEAM_MODEL", "claude-sonnet-5-5")
MAX_TOKENS = int(os.environ.get("AGENT_TEAM_MAX_TOKENS", "1200"))

COORDINATOR_PROMPT = (
    "You are the coordinator of a small team of expert advisors. "
    "You receive a question and each advisor's answer. Write a short synthesis: "
    "1) points of agreement, 2) disagreements or risks, 3) a clear recommended "
    "next step. Be direct. Answer in the same language as the question."
)


def load_agents(selected=None):
    agents = {}
    for f in sorted(AGENTS_DIR.glob("*.md")):
        if selected and f.stem not in selected:
            continue
        agents[f.stem] = f.read_text(encoding="utf-8")
    if not agents:
        sys.exit(f"No agents found in {AGENTS_DIR} (selection: {selected})")
    return agents


def ask(client, system, prompt):
    msg = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )
    return "".join(b.text for b in msg.content if b.type == "text")


def main():
    p = argparse.ArgumentParser(description="Ask a team of AI agents.")
    p.add_argument("question", nargs="?", help="Your question")
    p.add_argument("--agents", help="Comma-separated agent names (default: all)")
    p.add_argument("--list", action="store_true", help="List available agents")
    p.add_argument("--no-synthesis", action="store_true", help="Skip the coordinator")
    p.add_argument("--out", help="Save the full report to a Markdown file")
    args = p.parse_args()

    if args.list:
        for name in load_agents():
            print(name)
        return
    if not args.question:
        p.error("a question is required")
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY first (see .env.example)")

    selected = args.agents.split(",") if args.agents else None
    agents = load_agents(selected)
    client = anthropic.Anthropic()

    with ThreadPoolExecutor(max_workers=len(agents)) as pool:
        futures = {n: pool.submit(ask, client, s, args.question) for n, s in agents.items()}
        answers = {n: f.result() for n, f in futures.items()}

    report = [f"# Question\n\n{args.question}\n"]
    for name, text in answers.items():
        report.append(f"## {name}\n\n{text}\n")

    if not args.no_synthesis and len(answers) > 1:
        joined = "\n\n".join(f"### {n}\n{t}" for n, t in answers.items())
        synthesis = ask(client, COORDINATOR_PROMPT,
                        f"Question:\n{args.question}\n\nAdvisors' answers:\n{joined}")
        report.append(f"## Synthesis\n\n{synthesis}\n")

    output = "\n".join(report)
    print(output)
    if args.out:
        Path(args.out).write_text(output, encoding="utf-8")
        print(f"\nSaved to {args.out}")


if __name__ == "__main__":
    main()
