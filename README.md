# Universal Agentic Blog Posting System

**Architected & Developed by Arin Dewangan**

An advanced, agentic AI system designed to automate the entire lifecycle of blog content creation and publishing. This system uses a swarm of specialized AI agents to Research, Write, SEO-Optimize, Design, and Publish content to various platforms including WordPress, HTML/FTP sites, and custom APIs.

## 🚀 Key Features

*   **Agentic Architecture**: A Supervisor AI manages specialized sub-agents (Researcher, Writer, SEO Expert, Designer, Publisher).
*   **Universal Connectivity**:
    *   **WordPress**: Native API integration.
    *   **HTML/FTP**: Connects to static sites via FTP/SFTP, utilizing AI to "learn" your HTML templates.
    *   **Custom API**: Webhook support for headless CMS.
*   **AI Research**: Integrated `ResearchAgent` (via Tavily) to fetch real-time facts and data before writing.
*   **Image Generation**: Integrated `ImageGeneratorAgent` (DALL-E 3) to auto-create featured images.
*   **Smart Templating**: Point the AI to your website URL, and it will extract the HTML structure to generate perfectly formatted posts.
*   **History & Tracking**: Local database tracks every draft, published post, and error.

## 🛠️ Architecture

The system follows a modular "Swarm" pattern:

1.  **Orchestrator**: The central brain that receives user requests.
2.  **Research Agent**: Scours the web for up-to-date info.
3.  **Content Generator**: Uses LLMs (Ollama, OpenAI, Gemini) to draft the narrative.
4.  **Image Agent**: Visualizes the topic into a featured image.
5.  **SEO Optimizer**: Injects keywords, meta tags, and structures the slug.
6.  **Design Agent**: Formats the content into HTML, applying classes and layout.
7.  **Blog Feeder (Publisher)**: Adatper pattern to push the final HTML to the destination.

## 💻 Tech Stack

*   **Backend**: Python, FastAPI
*   **Frontend**: Vanilla HTML/JS (Lightweight, Single Page Application feel)
*   **AI/LLM**: Support for OpenAI (GPT-4o), Google (Gemini 1.5), and Local LLMs (Ollama/Mistral).
*   **Storage**: JSON (Profiles), SQLite (History).

## ⚡ Quick Start

### 1. Installation

```bash
git clone <repo-url>
cd article-gen
python -m venv venv
# Windows
.\venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configuration

Copy the example env file and add your keys:

```bash
cp .env.example .env
```

Edit `.env`:
*   `LLM_PROVIDER`: `openai` or `gemini` or `ollama`
*   `OPENAI_API_KEY`: Required for GPT-4 and DALL-E 3.
*   `TAVILY_API_KEY`: Required for Research Agent.
*   `GEMINI_API_KEY`: Required if using Gemini.

### 3. Run the Server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Open your browser to `http://localhost:8000/static/profiles.html` to start.

## 🌟 Usage Guide

1.  **Create a Connection**: Go to "Connections" and add your WordPress or FTP details.
2.  **HTML Sites**: If using FTP, enter a "Template Source URL" (e.g., one of your existing posts). The AI will analyze it and learn your layout.
3.  **Create Post**: Go to "Create Post".
    *   **Topic**: Enter your idea.
    *   **Advanced Options**: Check "Enable AI Research" for factual accuracy and "Generate Featured Image" for visuals.
4.  **Relax**: Watch the agents work. The result will be published automatically.

## 👨‍💻 Contributor

**Arin Dewangan** - Lead Developer & Architect
