---
description: Plan and implement a Python feature following best practices for type safety, async patterns, and testing
argument-hint: [feature description]
---

# New Python Feature Development

Plan and implement: $ARGUMENTS

## Approach:
1. **Research & Analysis**
   - Analyze existing codebase patterns
   - Identify dependencies and integration points
   - Check for similar implementations

2. **Design**
   - Design type-safe interfaces (Pydantic models, protocols)
   - Plan for async/await where appropriate
   - Consider event-driven patterns if applicable

3. **Implementation**
   - **Type Safety**: Full type hints, mypy strict compliance
   - **Async**: Use async/await for I/O operations
   - **Error Handling**: Specific exceptions, proper logging
   - **Naming**: Descriptive names (snake_case), no abbreviations

4. **Testing**
   - Write pytest tests (unit + integration)
   - Test behavior, not implementation
   - Aim for high coverage of critical paths

5. **Quality Checks**
   - Run: `ruff check .` (linting)
   - Run: `mypy .` (type checking)
   - Run: `pytest` (tests)
   - Format: `ruff format .`

Apply relevant skills: `python-coding`, `fastapi-patterns`, `langchain-agentic`, `event-driven-arch`
