### Approach-

I collected 25 Wikipedia articles about animals using the Wikipedia API. I split each article into smaller overlapping chunks, generated embeddings using all-MiniLM-L6-v2, and stored them in ChromaDB.

When a user asks a question, the system retrieves the top 3 most similar chunks and sends them, along with the question, to Gemma 3 1B through Ollama to generate an answer.

I created 10 test questions and evaluated retrieval using document-level hit-rate@3. To evaluate faithfulness, I used Qwen 2.5 7B as an LLM judge to check whether the generated answers were supported by the retrieved context. I also compared two answer-generation prompts.

### What I would improve-
I would add more varied test questions, including questions that do not mention the animal directly. I would also evaluate whether the retrieved chunks contain the answer, instead of only checking their document titles. Finally, I would remove irrelevant sections such as references where appropriate, test different retrieval settings, and compare more judge decisions with human-reviewed labels.

### What failed in this project and why-

- **Retrieval failure:** For the question “What is the largest animal in the world?”, the expected blue whale article was not among the top 3 retrieved results, and the retriever returned chunks from the Hippopotamus and African bush elephant articles instead. One possible reason could be that these chunks discussed large animals and were considered similar to the question. One retrieved chunk also contained references rather than actual information.

- **Unsupported answer:** For the  question “What is the largest animal in the world?”, the model answered “hippopotamus,” even though the retrieved context did not support that conclusion, and it did not contain anything to mention that the hippopotamus is the largest animal. It should have actually said that the context did not contain enough information. Changing the prompt did not fix this example, and the retriever remained unchanged.

- **Incorrect and irrelevant detail:** For a question about how emperor penguins care for their eggs, the original answer responded about feeding the chick and changed a detail from male to female. I updated the prompt to ask the model to answer the specific question and keep details in its answers. In the changed run, it correctly described the male penguin's actions. This was an improvement for just one example.

- **LLM judge errors:** Qwen model (the LLM judge) sometimes marked claims as unsupported even when they were explicitly present in the retrieved context. For example, it said the context did not mention polar bears eating walruses, even though it did. Thus, the faithfulness scores are raw judge estimates.
