# 📰 AI-Powered News Story Generator

A modern AI-powered tool that fetches, summarizes, and narratively generates news stories from the latest articles using **RAG (Retrieval-Augmented Generation)** and **LLMs (Large Language Models)**.  
This project combines **Milvus, LangChain, Ollama LLM, and Streamlit** to create structured and engaging news stories in a story-like, reader-friendly format.

---

## 🚀 Features

- Retrieve relevant news articles from APIs and databases.
- Generate **background stories** with educational, narrative flow.
- Produce **timeline-based, structured stories** of recent developments.
- Fully interactive **Streamlit frontend** for exploring news stories.
- Categorized timelines and impact indicators for quick insights.
- Easy integration with additional news sources or LLMs.

---

## 🧰 Tech Stack

- **Backend & API**: FastAPI, Uvicorn, Python
- **Vector Database / RAG**: Milvus
- **LLM / AI**: Ollama, LangChain
- **Frontend / UI**: Streamlit
- **Database / Storage**: Cassandra
- **Utilities**: Python-dotenv, Loguru, tqdm

---


## 📦 Installation

1. **Clone the repository**

```bash
git clone https://git.nuvoai.io/story_board/biomedical-story-engine.git
cd biomedical-story-engine
````

2. **Create a Python virtual environment**

**Linux / Mac:**

```bash
python -m venv venv
source venv/bin/activate
```

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

4. **Set environment variables**

Create a `.env` file in the root:

```
have a look in sample.env file
```

---

## ⚙️ Usage

### Run the Streamlit frontend

```bash
cd frontend
streamlit run app/main.py
```

### Running the Backend Api's

```python
uvicorn app.dataFetcher.main:app --reload --port 7001
```

---


---

## 📰 Example Output

**Background Story:**

> Malaria is a life-threatening disease caused by Plasmodium parasites, transmitted through the bites of infected female Anopheles mosquitoes…
> Over the years, research has advanced in rapid diagnostics, preventive vaccines, and combination therapies…

**Timeline / Recent Developments:**

| Date    | Category  | Title                          | Description                            | Impact | Source          |
| ------- | --------- | ------------------------------ | -------------------------------------- | ------ | --------------- |
| 2025-09 | Treatment | New Antimalarial Drug Approved | Clinical trials show high efficacy…    | High   | Nature Medicine |
| 2025-07 | Research  | Vaccine Efficacy Increased     | New formulations show better immunity… | Medium | WHO             |

---

## 🛠️ Contributing

1. Fork the repository
2. Create a new branch `feature/your-feature`
3. Commit your changes
4. Push to your branch
5. Create a Pull Request

---

---

## 💡 Notes

* The project is modular; you can replace the LLM (Ollama) with OpenAI, GPT4All, or others.
* Supports multi-category timelines, impact badges, and structured news storytelling.
* Designed for both educational and research purposes.

