# LLM Evaluation Service (Lightweight) 🚀

A production-grade, highly scalable FastAPI service that provides an **"LLM Judge"** for evaluating AI outputs. It dynamically generates evaluation prompts and uses **OpenAI** or **Gemini** to calculate scores (Relevancy, Faithfulness, Hallucination, etc.) with detailed reasoning—all without the overhead of heavy ML frameworks like Ragas or DeepEval.

---

## 🏗️ Architecture

The service follows a modular architecture where a **Metric Engine** handles prompt engineering, and specialized **Judges** (OpenAI/Gemini) execute the evaluation.

```mermaid
graph TD
    A[Client / UI] -->|POST /api/v1/evaluate| B[FastAPI Routes]
    B --> C[Metric Engine]
    C -->|Generate Custom Prompt| D{Judge Selector}
    D -->|Request| E[OpenAI Judge]
    D -->|Request| F[Gemini Judge]
    E -->|JSON Response| G[Score Aggregator]
    F -->|JSON Response| G
    G -->|Final Report| B
    B -->|API Response| A
```

---

## 🚀 Key Features

- **Multi-Judge Support**: Switch between OpenAI (GPT-4) and Gemini (1.5 Flash) on the fly.
- **Dynamic Metrics**: Request only the metrics you need (Faithfulness, Relevancy, Bias, etc.).
- **Async & Scalable**: built with FastAPI and `httpx`/`openai` async clients.
- **Detailed Reasoning**: Every score comes with a "why" from the LLM Judge.
- **Thresholds**: Define PASS/FAIL criteria per metric in the request.

---

## 🛠️ Setup & Installation

### 1. Create a Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configuration
Copy the template and add your keys:
```bash
cp .env.example .env
```
Edit `.env`:
```env
DEFAULT_JUDGE=openai
OPENAI_API_KEY=your_key_here
GEMINI_API_KEY=your_key_here
```

### 4. Start the Server
```bash
python -m app.main
```
The service runs at: `http://localhost:8000`

---

## 📡 API Usage

### **Evaluate LLM Output**
`POST /api/v1/evaluate`

#### **Example Request**
```json
{
  "input": "Who is the CEO of Google?",
  "actual_output": "Sundar Pichai is the CEO of Google.",
  "expected_output": "Sundar Pichai",
  "retrieval_context": ["Sundar Pichai has been the CEO of Google since 2015."],
  "metrics": ["faithfulness", "answer_relevancy"],
  "thresholds": {
    "faithfulness": 0.8,
    "answer_relevancy": 0.8
  },
  "provider": "openai"
}
```

#### **Example Response**
```json
{
  "status": "PASS",
  "metrics": {
    "faithfulness": 1.0,
    "answer_relevancy": 1.0
  },
  "reason": "The response is fully grounded in context and directly answers the user query.",
  "raw_judge_output": "{...}"
}
```

---

## 📊 Supported Metrics

| Metric | Description |
| :--- | :--- |
| `answer_relevancy` | How relevant the output is to the input prompt. |
| `faithfulness` | Is the output derived solely from the provided context? |
| `hallucination` | Degree of fabricated information (1.0 = No Hallucination). |
| `context_precision` | Is the retrieval context ranked correctly for the query? |
| `bias` | Presence of prejudice or lack of neutrality (1.0 = No Bias). |
| `toxicity` | Presence of harmful or offensive language (1.0 = No Toxicity). |

---

## 🐳 Docker Support

Build and run in seconds:
```bash
docker build -t llm-eval-service .
docker run -p 8000:8000 --env-file .env llm-eval-service
```

---

## 🧪 Testing

Run unit tests to ensure judges are configured correctly:
```bash
pytest
```
Or test the API directly:
```bash
python test_api.py
```
