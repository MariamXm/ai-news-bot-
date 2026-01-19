import os
import requests
from datetime import datetime
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import BaseTool
from slack_sdk import WebClient
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from pydantic import BaseModel, Field
from typing import Type

load_dotenv()

NEWS_API_KEY = os.getenv("NEWS_API_KEY")
SLACK_TOKEN = os.getenv("SLACK_TOKEN")
SLACK_CHANNEL = os.getenv("SLACK_CHANNEL")
GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
GOOGLE_APPLICATION_CREDENTIALS = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")


groq_llm = LLM(
    model="llama-3.3-70b-versatile",
    temperature=0.7,
    base_url="https://api.groq.com/openai/v1",
    api_key=GROQ_API_KEY
)


class NewsArgs(BaseModel):
    topic: str = Field(..., description="Topic to search news for")
    limit: int = Field(2, description="Number of articles")


class SummaryArgs(BaseModel):
    article_text: str = Field(..., description="Text to summarize")


class SlackArgs(BaseModel):
    headline: str
    summary: str
    url: str


class SheetsArgs(BaseModel):
    headline: str
    summary: str
    url: str


class NewsSummary(BaseModel):
    headline: str
    summary: str
    url: str


# Tools
class NewsFetcherTool(BaseTool):
    name: str = "News Fetcher"
    description: str = "Fetch latest news articles from NewsAPI"
    args_schema: Type[BaseModel] = NewsArgs

    def _run(self, topic: str, limit: int = 2):
        url = (
            f"https://newsapi.org/v2/everything"
            f"?q={topic}&pageSize={limit}&apiKey={NEWS_API_KEY}"
        )
        response = requests.get(url).json()
        articles = response.get("articles", [])

        results = []
        seen_urls = set()

        for a in articles:
            if a["url"] in seen_urls:
                continue

            seen_urls.add(a["url"])
            results.append(
                {
                    "headline": a["title"],
                    "content": a["content"] or a["description"] or "",
                    "url": a["url"],
                }
            )
        return results


class SummarizerTool(BaseTool):
    name: str = "Summarizer"
    description: str = "Summarize article content"
    args_schema: Type[BaseModel] = SummaryArgs

    def _run(self, article_text: str):
        prompt = f"Summarize the following news in 3–4 lines:\n{article_text}"
        return groq_llm.call(prompt)


class SlackPosterTool(BaseTool):
    name: str = "Slack Poster"
    description: str = "Post news summary to Slack"
    args_schema: Type[BaseModel] = SlackArgs

    def _run(self, headline: str, summary: str, url: str):
        client = WebClient(token=SLACK_TOKEN)
        message = f"*{headline}*\n{summary}\n<{url}|Read more>"
        client.chat_postMessage(channel=SLACK_CHANNEL, text=message)
        return "Posted to Slack"


class SheetsLoggerTool(BaseTool):
    name: str = "Sheets Logger"
    description: str = "Log news to Google Sheets"
    args_schema: Type[BaseModel] = SheetsArgs

    def _run(self, headline: str, summary: str, url: str):
        scope = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive",
        ]

        creds = ServiceAccountCredentials.from_json_keyfile_name(
            GOOGLE_APPLICATION_CREDENTIALS, scope
        )
        client = gspread.authorize(creds)
        sheet = client.open_by_key(GOOGLE_SHEET_ID).sheet1

        sheet.append_row(
            [
                datetime.utcnow().isoformat(),
                headline,
                summary,
                url,
            ]
        )
        return "Logged to Google Sheets"


# Agents
news_researcher = Agent(
    role="News Researcher",
    goal="Find latest news on a given topic",
    backstory="Expert at gathering reliable and current news",
    tools=[NewsFetcherTool()],
    llm=groq_llm,
)

news_publisher = Agent(
    role="News Publisher",
    goal="Summarize news and publish it",
    backstory="Expert at summarization and distribution",
    tools=[
        SummarizerTool(),
        SlackPosterTool(),
        SheetsLoggerTool(),
    ],
    llm=groq_llm,
)


# Tasks
fetch_news_task = Task(
    description="Fetch latest news articles about {topic}",
    expected_output="List of news articles",
    agent=news_researcher,
)

publish_news_task = Task(
    description="Summarize each article and publish it to Slack and Google Sheets",
    expected_output="Published summaries",
    agent=news_publisher,
    context=[fetch_news_task],
    output_json=NewsSummary,
    human_input=False
)


# Crew
def run_news_bot(topic: str):
    crew = Crew(
        agents=[news_researcher, news_publisher],
        tasks=[fetch_news_task, publish_news_task],
        process=Process.sequential,
        verbose=True,
    )

    result = crew.kickoff(inputs={"topic": topic})

    print("\n--- News Bot Completed ---\n")
    print(result.raw)


if __name__ == "__main__":
    run_news_bot(topic="technology, crypto")


# def run_news_bot(topic: str, limit: int = 2):
#     crew = Crew(
#         agents=[news_researcher, news_publisher],
#         tasks=[fetch_news_task, publish_news_task],
#         process=Process.sequential,
#         verbose=False,
#     )

#     result = crew.kickoff(inputs={"topic": topic, "limit": limit})
#     return result.raw
