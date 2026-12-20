# Animal Wiki RAG Evaluation

A retrieval-augmented generation (RAG) system that answers questions about animals using 25 Wikipedia articles. The project also evaluates retrieval hit-rate and answer faithfulness.

## Overview

The system retrieves relevant information from Wikipedia articles and provides it to a language model to generate an answer.

The project has two main parts:

1. **RAG pipeline:** Collect documents, split them into chunks, create embeddings, retrieve relevant chunks and generate an answer.
2. **Evaluation:** Measure document-level retrieval hit-rate and assess whether generated answers are supported by the retrieved context.

## Workflow

### Data preparation

1. Collect 25 animal articles using the Wikipedia API.
2. Save the article text and source details in JSON format.
3. Split each article into smaller chunks.
4. Create embeddings for the chunks.
5. Store the chunks and their embeddings in a local Chroma database.

### Question answering

1. Convert the user's question into an embedding.
2. Retrieve the top 3 most similar chunks from Chroma.
3. Send the question and retrieved chunks to the language model.
4. Generate an answer using the retrieved context.

## Tools and technologies

- **Python** — connects the components and runs the evaluation.
- **Wikipedia API** — collects animal articles.
- **LangChain text splitters** — splits articles into chunks.
- **Sentence Transformers** — creates embeddings using `all-MiniLM-L6-v2`.
- **ChromaDB** — stores and retrieves chunks and embeddings.
- **Ollama** — runs the models locally.
- **Gemma 3 1B** — generates answers.
- **Qwen 2.5 7B** — acts as an LLM judge for faithfulness.

## Project files

| File | Purpose |
|---|---|
| `collect_data.py` | Collects Wikipedia article text and source details. |
| `inspect_data.py` | Checks the number and length of collected documents. |
| `chunk_data.py` | Splits documents into chunks and saves them. |
| `create_database.py` | Creates embeddings and stores them in Chroma. |
| `test_retrieval.py` | Tests retrieval for a sample question. |
| `rag.py` | Retrieves context and generates an answer. |
| `test_questions.json` | Contains test questions and expected document titles. |
| `evaluate_retrieval.py` | Calculates document-level hit-rate@3. |
| `evaluate_faithfulness.py` | Generates answers and saves them with retrieved context. |
| `judge_faithfulness.py` | Uses an LLM judge to score answer faithfulness. |

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/animal-wiki-rag-evaluation.git
cd animal-wiki-rag-evaluation
```

Replace `YOUR_USERNAME` with the GitHub username that owns the repository.

### 2. Install Python dependencies

```bash
pip install requests langchain-text-splitters sentence-transformers chromadb ollama
```

### 3. Set up Ollama models

Install and start [Ollama](https://ollama.com/), then download the models:

```bash
ollama pull gemma3:1b
ollama pull qwen2.5:7b
```

The embedding model is downloaded when the scripts first load it. The first run may therefore take longer.

## Run the project

Run these commands from the project folder:

```bash
python collect_data.py
python inspect_data.py
python chunk_data.py
python create_database.py
```

To test retrieval:

```bash
python test_retrieval.py
```

To ask a question:

```bash
python rag.py
```

Example:

```text
Ask a question about animals: What do pandas eat?
```

The script prints an answer and the sources of the retrieved chunks.

## Evaluation

### Retrieval hit-rate@3

For each test question, the system retrieves the top 3 chunks and checks whether at least one chunk comes from the expected document.

```text
Hit-rate@3 = Number of questions with a hit / Total questions
```

Run:

```bash
python evaluate_retrieval.py
```

This is a **document-level** measure: it checks the source title, but does not guarantee that the retrieved chunk contains the answer.

### Answer faithfulness

Faithfulness measures whether claims in a generated answer are supported by the retrieved context.

```text
Faithfulness = Supported claims / Total claims in the answer
```

The project uses Qwen 2.5 7B as an **LLM judge**. It identifies claims in each answer and checks them against the retrieved chunks.

To generate answers and context:

```bash
python evaluate_faithfulness.py
```

To judge them:

```bash
python judge_faithfulness.py
```

Check the input and output filenames at the top of the scripts before running. Output CSV files may be overwritten if they already exist.

The reported average is the **mean of the per-answer scores** for successfully scored answers. Answers with no claims or invalid judge output are excluded and should be reported separately.

## Baseline results

The initial evaluation used **10 test questions**:

| Metric | Baseline result |
|---|---:|
| Document-level hit-rate@3 | **90%** (9/10 questions) |
| Average faithfulness, judged by Qwen 2.5 7B | **80%** (10/10 answers scored) |

These results describe this small test set. They are not a measure of performance on every possible question.

A second experiment with an updated answer-generation prompt is in progress. Its results will be added after evaluation.

## Observed limitations

- The test set is small, and many questions include the animal's name.
- A document-level hit does not guarantee that the retrieved chunk contains the answer.
- The retriever can return multiple chunks from the same article.
- The LLM judge may make mistakes, so faithfulness scores are estimates.
- A faithful answer is not necessarily factually correct or complete.
- Wikipedia articles can change, so collecting the data again may produce different results.

## Data source and attribution

The source articles are from [Wikipedia](https://en.wikipedia.org/). The collection script records each article's title, URL, revision ID and timestamp.

Wikipedia content has attribution and reuse requirements. Review the applicable terms before redistributing article text or derived chunks in this repository:

- [Reusing Wikipedia content](https://en.wikipedia.org/wiki/Wikipedia:Reusing_Wikipedia_content)
- [Wikimedia Terms of Use](https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use)

## Future improvements

- Add more varied questions, including questions that do not name the animal.
- Evaluate whether retrieved **chunks**, rather than only document titles, contain the answer.
- Improve the answer prompt and compare results.
- Test different chunk sizes, embedding models or retrieval settings.
- Inspect more LLM-judge decisions against the retrieved context.
