# 📰 AI News Automation Agent (CrewAI)

Autonomous multi-agent system that fetches news, summarizes articles using LLMs, posts updates to Slack, and logs results in Google Sheets.

Built with **CrewAI + Groq LLM + NewsAPI + Slack API + Google Sheets API**

---

## 🚀 Overview

This project automates a complete news workflow:

- Fetch latest news from NewsAPI  
- Summarize articles using LLM  
- Publish summaries to Slack  
- Store results in Google Sheets  
- Run fully autonomously with CrewAI agents  

---

## 🤖 Agents

**News Researcher**
- Fetches latest articles

**News Publisher**
- Summarizes news using LLM  
- Posts to Slack  
- Logs to Google Sheets  

---

## 🧠 Concepts Used

- Multi-Agent Orchestration  
- Tool Calling  
- LLM Summarization  
- API Integrations  
- Workflow Automation  

---

## 🛠 Tech Stack

Python • CrewAI • Groq • NewsAPI • Slack SDK • Google Sheets API

---

## ⚙️ Setup

### 1. Clone Repo
```bash
git clone https://github.com/yourusername/news-automation-agent.git
cd news-automation-agent
```

### 2. Install Dependencies
```bash
python -m venv venv
venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

### 3. Add Environment Variables

Create `.env`:

```
NEWS_API_KEY=your_key
GROQ_API_KEY=your_key
SLACK_TOKEN=your_token
SLACK_CHANNEL=your_channel_id
GOOGLE_SHEET_ID=your_sheet_id
GOOGLE_APPLICATION_CREDENTIALS=service_account.json
```

---

## ▶️ Run

```bash
python main.py
```

The agent will fetch, summarize, post to Slack, and save results to Google Sheets.

---
