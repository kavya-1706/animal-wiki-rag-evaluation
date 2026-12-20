# Animal Wiki RAG Evaluation

A retrieval-augmented question-answering system built using 25 Wikipedia articles about animals. The project evaluates document-level retrieval hit-rate and answer faithfulness, and compares two answer-generation prompts.

## Results

The following are saved results from a test set with 10 questions. The two Qwen evaluations used different answer-generation prompts. The reported faithfulness scores are **raw LLM-judge estimates**, not verified accuracy.

| Evaluation | Result | Details |
|---|---:|---|
| Document-level hit-rate@3 | 90% | 9 of 10 questions had a chunk from the expected document in the top three. |
| Original prompt: Qwen-judged average faithfulness | 80% | 10 of 10 answers scored. |
| Updated prompt: Qwen-judged average faithfulness | 85% | 10 of 10 answers scored. |

The retriever was unchanged for the prompt comparison. A separate initial experiment using Gemma as both generator and judge produced a raw 95.56% score (`faithfulness_judged.csv`); its judge made errors and its score is not directly comparable as a prompt-only experiment because the judge differs.

**Known judge errors:** In the updated run, Qwen marked the claims that polar bears eat walruses and penguin parents take turns caring for the chick as unsupported, although the retrieved contexts explicitly contain those statements. Consequently, the raw 80% and 85% scores should not be interpreted as verified improvement. The test set is small and most questions name the animal.

## Flow-

### 1. Prepare the data for RAG

1. `collect_data.py` retrieves 25 article extracts through the Wikipedia API and saves the text, title, URL, revision ID and timestamp in `wiki_animals.json`.
2. `inspect_data.py` prints the document count and text lengths for a basic data check.
3. `chunk_data.py` uses LangChain's `RecursiveCharacterTextSplitter` to split the articles into chunks of up to 1000 characters, with an overlap of 200 characters. It saves the text and source metadata in `animal_chunks.json`.
4. `create_database.py` uses the Sentence Transformers model `all-MiniLM-L6-v2` to create chunk embeddings. It stores the vectors, text and metadata in a local persistent Chroma database using cosine distance.

The saved dataset contains **25 documents and 1741 chunks**. Chunk IDs and metadata link each chunk back to its source article.

### 2. Answer a question

1. `rag.py` converts the user's question into an embedding.
2. Chroma retrieves the **top three chunks** closest to the question.
3. The script combines the question, retrieved chunks and instructions into a prompt.
4. The local `gemma3:1b` model, served through Ollama, generates an answer. The script prints the answer and the retrieved source URLs.

The displayed sources are the sources of the retrieved chunks. 

### 3. Evaluate the system

`test_questions.json` has a list of questions and its expected Wikipedia article title.

- **Retrieval:** `evaluate_retrieval.py` checks whether at least one of the top three chunks comes from the expected document for each question in `test_questions.json`.

- **Faithfulness:** `evaluate_faithfulness.py` saves each generated answer with the exact context supplied to Gemma.
`judge_faithfulness.py` asks the local `qwen2.5:7b` model to identify answer claims and judge whether each is supported by that context.

## Tools

- Python, Requests and the Wikipedia API for collection
- LangChain text splitters for chunking
- Sentence Transformers (`all-MiniLM-L6-v2`) for embeddings
- ChromaDB for local vector storage and retrieval
- Ollama with Gemma 3 1B for generation and Qwen 2.5 7B for judging

## Setup

1. Clone the repository and enter the project directory:

   ```bash
   git clone https://github.com/kavya-1706/animal-wiki-rag-evaluation.git
   cd animal-wiki-rag-evaluation
   ```

2. Install the Python packages in your Python environment:

   ```bash
   python -m pip install requests langchain-text-splitters sentence-transformers chromadb ollama
   ```

3. Install and start [Ollama](https://ollama.com/), then download the models:

   ```bash
   ollama pull gemma3:1b
   ollama pull qwen2.5:7b
   ```

## Run the pipeline

The repository contains `wiki_animals.json` and `animal_chunks.json`. To build the local Chroma database from the saved chunks and ask a question:

```bash
python create_database.py
python rag.py
```

To rebuild the data and chunks from the Wikipedia API instead:

```bash
python collect_data.py
python inspect_data.py
python chunk_data.py
python create_database.py
```

**Recollecting overwrites `wiki_animals.json`, and rechunking overwrites `animal_chunks.json`.** 

Wikipedia content can change. A new collection may not match the saved evaluation results. 

The database script uses upsert, so if the source data or chunking changes, delete the old collection before indexing so old chunks are not retained.

To test a sample retrieval:

```bash
python test_retrieval.py
```

## Run the evaluation

The saved test set contains **10 questions**, each with one expected document title.

### Retrieval hit-rate@3

```bash
python evaluate_retrieval.py
```

For each question, this checks whether an expected title occurs among the source titles of the top three retrieved chunks:

```text
Document-level hit-rate@3 = questions with a hit/total questions
```

This is a document-level check: a chunk from the expected document might still lack the answer. A relevant alternative document can also be counted as a miss if it is not the single labelled expected title.

### Answer faithfulness

```bash
python evaluate_faithfulness.py
python judge_faithfulness.py
```

The first script saves each question, answer and retrieved context. The second asks Qwen to decompose the answer into claims and label each as supported or unsupported by that context:

```text
Per-answer faithfulness = supported claims / total claims
Average faithfulness = mean of the scores for successfully scored answers
```

The average is a **per-answer (macro) average**. Rows with no factual claims or invalid judge output are excluded, report their counts separately. An answer can be faithful to the retrieved context while still being incorrect or incomplete.

**These commands overwrite output files.** In the current scripts, the output of `evaluate_faithfulness.py` and the input of `judge_faithfulness.py` are `faithfulness_review_promptchanged.csv`; the judge writes `faithfulness_judged_qwen_promptchanged.csv`. Copy existing results or change the paths before rerunning to preserve an experiment.

## Observed failures and limitations

- **Retrieval:** For “What is the largest animal in the world?”, the expected Blue whale article was not in the top three. Retrieved sources were Hippopotamus and African bush elephant. One retrieved chunk contained “See also” and references rather than useful evidence.
- **Answer generation:** Both prompt runs answered that the hippopotamus was the largest animal, although the retrieved context did not support that conclusion.
- **Prompt comparison:** For the penguin question, the original answer changed a male/female detail and discussed feeding a chick; the updated prompt produced an answer supported by the retrieved egg-incubation passage. This is one observed example, not proof of general improvement.
- **Judge reliability:** The judge can miss evidence or label claims incorrectly. Inspect representative rows and report errors when interpreting the metric.
- **Dataset and evaluation:** The small test set, single expected title per question, repeated chunks from the same article, and document-level hit criterion limit the conclusions. Wikipedia text and package/model versions may change on rerun.

## Files

| File | Purpose |
|---|---|
| `collect_data.py`, `wiki_animals.json` | Collect and store the Wikipedia article extracts and source metadata. |
| `inspect_data.py` | Print document count and lengths. |
| `chunk_data.py`, `animal_chunks.json` | Split articles and store the resulting chunks. |
| `create_database.py` | Embed and index chunks locally in Chroma. |
| `test_retrieval.py`, `rag.py` | Test retrieval and run question answering. |
| `test_questions.json`, `evaluate_retrieval.py` | Store test questions and calculate document-level hit-rate. |
| `evaluate_faithfulness.py`, `judge_faithfulness.py` | Generate answers and context, then score with an LLM judge. |
| `faithfulness_review*.csv`, `faithfulness_judged*.csv` | Saved answer/context records and raw judge results from the experiments. |

## Data source and reuse

Article extracts are from [English Wikipedia](https://en.wikipedia.org/). The saved document records retain source URLs, revision IDs and timestamps; chunks retain their source URLs and revision IDs. Wikipedia content has attribution and licence requirements. Consult [Reusing Wikipedia content](https://en.wikipedia.org/wiki/Wikipedia:Reusing_Wikipedia_content) and the [Wikimedia Terms of Use](https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use) when using or redistributing the saved article text, chunks and evaluation excerpts.