# 🚀 LIVE DEMO LINK
**[👉 Click Here to Test the InterVue AI Agent]https://intervue-ai-agent-7ruvdddd5e99o6wu9tr8c4.streamlit.app/**

# 🤖 InterVue AI - Intelligent Interview Agent

## 🏆 Project Overview
InterVue AI is an autonomous interviewing agent designed to streamline the technical screening process for HR teams. It accepts a candidate's resume (PDF), analyzes their skills, and conducts a real-time, context-aware technical interview using Google Gemini and LangChain.

**Built for the AI Agent Development Challenge.**

## 🌟 Key Features
* **Resume Parsing:** Automatically extracts skills from PDF resumes.
* **Context-Aware Questions:** Generates technical questions based specifically on the candidate's experience.
* **LangChain Integration:** Uses LangChain for robust state management and model interaction.
* **Real-time Feedback:** (Optional) Evaluates answers dynamically.

## 🛠️ Tech Stack
* **Frontend:** Streamlit
* **AI Model:** Google Gemini Pro (via `langchain-google-genai`)
* **Orchestration:** LangChain
* **Language:** Python

## 🚀 How to Run Locally
1.  Clone the repository.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Add your API Key to a `.env` file:
    ```
    GEMINI_API_KEY=your_key_here
    ```
4.  Run the app:
    ```bash
    streamlit run app.py

    ```
