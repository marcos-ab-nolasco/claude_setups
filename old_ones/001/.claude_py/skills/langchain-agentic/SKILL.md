---
name: langchain-agentic
description: LangChain patterns for RAG, agents, chains, memory, tools. Use for agentic AI systems.
---

# LangChain Agentic Patterns

## RAG (Retrieval Augmented Generation)
- **Vector stores**: ChromaDB, Pinecone, Weaviate - choose based on scale
- **Embeddings**: Use consistent model (OpenAI, sentence-transformers)
- **Chunking**: Proper chunk size/overlap (typically 500-1000 tokens, 10-20% overlap)
- **Retrieval**: Similarity search with score threshold, MMR for diversity
- **Metadata**: Store source, timestamps for filtering/citation

## Agents
- **Agent types**: Choose ReAct, OpenAI Functions, or Structured Chat based on needs
- **Tools**: Clear descriptions, type-safe inputs (Pydantic)
- **Error handling**: Tools should catch errors, return clear messages
- **Memory**: ConversationBufferMemory, or custom for persistence
- **Callbacks**: Use for logging, monitoring, debugging

## Chains
- **LCEL (LangChain Expression Language)**: Prefer for new code
- **Type safety**: Use RunnableSequence, typed inputs/outputs
- **Streaming**: Use `.astream()` for real-time responses
- **Error handling**: Use fallbacks, retries with `.with_retry()`

Example:
```python
chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)
```

## Memory & State
- **Conversation memory**: Buffer, window, or summary based on length
- **Persistence**: Redis, DynamoDB for production
- **State management**: LangGraph for complex stateful agents
- **Context window**: Monitor token usage, truncate if needed

## Custom Tools
- **Pydantic models**: Define tool inputs as Pydantic models
- **Type hints**: Full type hints for reliability
- **Async**: Tools doing I/O should be async
- **Descriptions**: Clear, specific descriptions for agent selection

Example:
```python
class SearchInput(BaseModel):
    query: str = Field(description="Search query string")

@tool
async def search_docs(query: SearchInput) -> str:
    """Search documentation for relevant info."""
    results = await vector_store.asimilarity_search(query.query)
    return format_results(results)
```

## Vector Store Patterns
- **Indexing**: Batch upsert, use async operations
- **Metadata filtering**: Pre-filter before similarity search
- **Hybrid search**: Combine semantic + keyword when needed
- **Update strategy**: Incremental updates vs full re-index

## Monitoring & Observability
- **Callbacks**: LangChain callbacks for metrics
- **Tracing**: LangSmith or custom tracing
- **Costs**: Track token usage per operation
- **Performance**: Monitor retrieval latency, LLM latency

## Testing
- **Mock LLMs**: Use FakeLLM for testing chains
- **Mock retrievers**: Test RAG logic independently
- **Integration tests**: Test full agent flows
- **Evaluation**: Use LangChain evaluation tools
