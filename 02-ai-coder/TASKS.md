# AI Coder — task list

Every lecture and build for [phase 2](README.md), by my study week. Lecture list taken from the
[course page](https://www.udemy.com/course/ai-coder-from-vibe-coder-to-agentic-engineer/).

A ticked **Build** line means the files are in this repo; the unticked line under it is running it
for real.

**95 lectures · 16h 15m**

## Week 9 · Oct 26–30 · Vibe coding · foundations

14 lectures · 2h 03m of video

**Lectures**

_Course week 1, day 1_

- [ ] Welcome to the Course: Building a 3D Game with Cursor AI · 10m
- [ ] Building a First-Person Shooter Game with Cursor AI Agent · 7m
- [ ] The Missing Manual for Agentic AI Coding · 7m
- [ ] Meet Your Instructor & the 3-Week AI Coder Course Roadmap · 8m
- [ ] Your Complete Path to Mastering AI Coding Agents · 4m
- [ ] Vibe Coding, Agentic Coders & Coding Agents Like Claude Code · 9m
- [ ] The 8 Stages of AI Coding: From ChatGPT to Agent Orchestration · 11m
- [ ] Wrapping Up: Your Unique Agentic Coding Journey Ahead · 3m

_Course week 1, day 2_

- [ ] How LLMs Work: Tokens, Memory, and Reasoning Explained · 11m
- [ ] Tools, Loops, and the Definition of AI Agents · 8m
- [ ] Context Engineering: System Prompts, Context Windows & agents.md · 13m
- [ ] Mastering agents.md: Context Window Strategy for Coding Agents · 12m
- [ ] The Evolution of AI Coding Workflows: From YOLO to Ralph Loops · 13m
- [ ] Beyond the Hype: Comparing LLMs on Artificial Analysis · 7m

**Build**

- [x] [`AGENTS.md`](../AGENTS.md) for this repo — the context file the day 2 lectures cover
- [ ] Compare three models for coding on Artificial Analysis; note the pick in the log

## Week 10 · Nov 2–6 · Vibe coding · IDE agents

13 lectures · 2h 08m of video

**Lectures**

_Course week 1, day 3_

- [ ] Hands-On with Cursor, Copilot, Codex & Agentic Vibe Coding · 8m
- [ ] Exploring the agents.md File and Cursor Settings for Vibe Coding · 10m
- [ ] Building a Kanban App with the Cursor AI Agent in YOLO Mode · 10m
- [ ] Building a Kanban Board with GitHub Copilot in VS Code · 15m
- [ ] OpenAI Codex VS Code Extension: Zero-Shot Kanban App Build · 10m
- [ ] Building a Kanban App with Antigravity IDE and Gemini 3 Pro · 11m
- [ ] Cursor vs Copilot vs Codex vs Antigravity: Final Verdict · 4m

_Course week 1, day 4_

- [ ] YOLO Mode: Choosing the Right LLM for Agentic Coding in IDEs · 9m
- [ ] Five Principles for Successful Vibe Coding: Be the Boss · 11m
- [ ] Responsible YOLO Coding: Setting Up OpenRouter for AI Projects · 14m
- [ ] YOLO Mode: Building a Next.js Website with GPT Codex in Cursor · 11m
- [ ] Adding an AI Digital Twin Chat with OpenRouter & Vibe Coding · 8m
- [ ] Tutorials, Code Reviews with Opus, and Cross-Model Collaboration · 8m

**Build**

- [x] **Project 1 — Personal site with an AI digital twin** — [`01-digital-twin/`](01-digital-twin/)
- [ ] Fill in my own profile, add an OpenRouter key, deploy to Vercel
- [ ] Zero-shot Kanban in two IDE agents and write down which did better

## Week 11 · Nov 9–13 · Vibe coding · full stack

7 lectures · 1h 19m of video

**Lectures**

_Course week 1, day 5_

- [ ] Karpathy on Vibe Coding & Rules for Building a Commercial MVP · 11m
- [ ] Web Apps 101: Front-End, Back-End, APIs & Docker Setup · 11m
- [ ] Setting Up a Full-Stack Project with GitHub Copilot & FastAPI · 12m
- [ ] Building Step-by-Step with AI Copilot: Planning & Scaffolding · 12m
- [ ] Building a Kanban App with GitHub Copilot, Docker & FastAPI · 12m
- [ ] Building a Kanban App with GitHub Copilot: Debugging Drag and Drop · 10m
- [ ] AI Assistant Kanban App Complete: Copilot, OpenRouter & Week 1 Wrap · 12m

**Build**

- [x] **Project 2 — Kanban board you can chat with** — [`02-kanban/`](02-kanban/) (FastAPI, Docker, tool-calling assistant)
- [ ] Run it in Docker with my key and drive the board from chat

## Week 12 · Nov 16–20 · Vibe engineering · Claude Code

11 lectures · 1h 59m of video

**Lectures**

_Course week 2, day 1_

- [x] Welcome to Pro Week: From Vibe Coding to Vibe Engineering · 9m
- [x] The Rise of Claude Code: History, Setup & Installation in VS Code · 12m
- [x] Getting Started with Claude Code CLI: Init, Context & Testing · 11m
- [x] Claude Code Review: Fixing Hallucinations & Refactoring Code · 15m
- [x] OpenCode: Use Free Models Like GLM 4.7 as a Claude Code Alternative · 11m
- [x] AMP Code, OpenCode & Claude Code with OpenRouter and Ollama · 14m

_Course week 2, day 2_

- [x] Claude Code Commands, Shortcuts & Configuration Deep Dive · 12m
- [x] Sessions, Checkpoints & Git: Managing Your Claude Code Workflow · 10m
- [x] Claude Code Checkpoints, Rewind, and YOLO Mode Explained · 7m
- [x] Claude Code YOLO Mode: Bypass Permissions for Autonomous Coding · 7m
- [x] Ralph Loops in Claude Code: Autonomous Agent Coding on Autopilot · 12m

**Build**

- [x] Kanban [`CLAUDE.md`](02-kanban/CLAUDE.md) and a Ralph loop setup — [`02-kanban/ralph/`](02-kanban/ralph/)
- [ ] Run the Ralph loop on a branch in a sandbox until it reports `DONE`

## Week 13 · Nov 23–27 · Vibe engineering · MCP, skills, plugins

7 lectures · 1h 20m of video

**Lectures**

_Course week 2, day 3_

- [x] MCP, Skills & Plugins: The Big Three Building Blocks of Claude Code · 10m
- [x] MCP Servers Explained: Hosts, Clients, and Discovery for Claude Code · 13m
- [x] Adding MCP Servers to Claude Code: Context7 & Polygon IO · 12m
- [x] Skills vs MCP: Claude Code's Simpler Way to Add Abilities · 13m
- [x] Skills Marketplaces: Installing Agent Browser in Claude Code · 13m
- [x] Claude Code Plugins: Marketplace, Installation & Best Practices · 9m
- [x] MCP vs Skills vs Plugins: Choosing the Right Claude Code Setup · 9m

**Build**

- [x] Context7 MCP server — [`02-kanban/.mcp.json`](02-kanban/.mcp.json) — and the [`add-board-action`](02-kanban/.claude/skills/add-board-action/SKILL.md) skill
- [ ] Use both in a Claude Code session on the Kanban repo

## Week 14 · Nov 30–Dec 4 · Vibe engineering · Jira to PR

12 lectures · 2h 14m of video

**Lectures**

_Course week 2, day 4_

- [x] Building with Claude Code, Jira, MCP & Plugins Workflow · 11m
- [x] Connecting Claude Code to Jira MCP Server & GitHub Repository · 10m
- [x] Setting Up GitHub MCP Server & Featured Dev Plugin in Claude Code · 12m
- [x] Claude Code Autonomy: From Jira Issue to PR via MCP Server · 11m
- [x] Claude Code Builds a Full Next.js App from a Jira Ticket · 11m
- [x] Debugging Strategies for Claude Code: A Disciplined Approach · 12m

_Course week 2, day 5_

- [x] Building a SaaS Platform: Claude Code Skills & Claude.md Setup · 11m
- [x] Writing claude.md and Creating Custom Skills for Cerebras · 11m
- [x] Setting Up Jira Tickets for Claude Code to Build Our V1 Product · 8m
- [x] Building Features with Claude Code, Jira, and FastAPI · 13m
- [x] Testing the AI Legal Doc Generator with Cerebras and Claude Code · 11m
- [x] Final PR Merge, Full SaaS Demo & Week 2 Victory in Claude Code · 14m

**Build**

- [x] **Project 3 — SaaS legal assistant** with PDF download, built ticket by ticket — [`03-legal-assistant/`](03-legal-assistant/)
- [ ] Run it with my own Cerebras or OpenRouter key and download a real draft

## Week 15 · Dec 7–11 · Expert · sub-agents, hooks, sandboxes

18 lectures · 2h 59m of video

**Lectures**

_Course week 3, day 1_

- [ ] Claude Code Pro: Sub-Agents, Hooks, Swarms & Controlled Chaos · 9m
- [ ] Setting Up the FiNALLY Project: Our Multi-Agent Trading App · 10m
- [ ] Creating Custom Slash Commands in Claude Code · 11m
- [ ] Building Agents & Sub-Agents with Claude Code and Codex CLI · 12m
- [ ] Subagents vs Agent Teams in Claude Code with Codex Review · 9m
- [ ] Claude Code Hooks: Auto-Trigger Reviews with Events & Commands · 9m
- [ ] Building Custom Claude Code Plugins and Marketplaces · 13m

_Course week 3, day 2_

- [ ] Claude Code Sandboxing and Cloud Execution Deep Dive · 8m
- [ ] Remote Execution & Cloud Sandboxes with Claude Code on the Web · 10m
- [ ] Setting Up Claude Code Sandbox & GitHub Integration · 13m
- [ ] 5 Ways to Run Claude Code Remotely: Cloud, Web, Mobile & GitHub · 12m
- [ ] Third-Party Cloud Sandboxes: Running Claude Code on Sprites.dev · 10m
- [ ] Cloud Sandbox Recap: YOLO Mode with Sprites.dev & GitHub PRs · 8m

_Course week 3, day 3_

- [ ] Large Codebases with Claude Code, Codex & Sprites.dev · 9m
- [ ] Best Practices for Using Claude Code on Large Team Codebases · 11m
- [ ] Driving Claude Code Programmatically with Claude Agent SDK · 9m
- [ ] Claude Cowork: Agentic AI for Everyday Tasks Demo · 6m
- [ ] OpenClaw: Your Personal AI Sidekick via Telegram & WhatsApp · 11m

**Build**

- [ ] Custom slash command, a sub-agent and a review hook on the capstone repo

## Week 16 · Dec 14–18 · Expert · agent teams, capstone

13 lectures · 2h 14m of video

**Lectures**

_Course week 3, day 4_

- [ ] Claude Code Agent Teams: Swarms and Orchestration · 12m
- [ ] Setting Up Claude Code Agent Teams for Full-Stack Development · 10m
- [ ] Multi-Agent Team Build: Live Trading Dashboard with Claude Opus · 14m
- [ ] GSD: Spec-Driven Design Meets Multi-Agent Orchestration · 13m
- [ ] Building a Trading Platform with Claude GSD: A 5-Hour Deep Dive · 10m
- [ ] GSD vs Claude Agent Teams: Side-by-Side UI Comparison & Wrap-Up · 8m

_Course week 3, day 5_

- [ ] Gastown: Orchestrating Swarms of Claude Code Agents · 13m
- [ ] Gastown's Parallel Polecats: Claude Code Agents Build in Chaos · 11m
- [ ] Gastown vs Claude Agent Teams vs GSD: Multi-Agent Orchestrators · 11m
- [ ] Codex Wins: Final Trader Workstation with Live Market Data · 14m
- [ ] Final Deployment, Course Wrap-Up & Coding Agent Best Practices · 9m
- [ ] Course Recap: From Vibe Coding to Agentic Engineer · 4m

_Bonus_

- [ ] Bonus Lecture - Your Exclusive Links · 3m

**Build**

- [ ] **Project 4 — Trading workstation capstone** on live market data
- [ ] Course certificate

