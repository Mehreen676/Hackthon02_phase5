# AI Chatbot Implementation Research

**Document Status**: Final
**Last Updated**: 2026-02-06
**Research Scope**: z.ai API Integration, MCP Tool Design, Streaming Implementation, Rate Limiting

---

## Table of Contents

1. [z.ai API Integration](#1-zai-api-integration)
2. [MCP Tool Design Patterns](#2-mcp-tool-design-patterns)
3. [Streaming Implementation](#3-streaming-implementation)
4. [Rate Limiting for FastAPI](#4-rate-limiting-for-fastapi)

---

## 1. z.ai API Integration

### 1.1 OpenAI SDK Compatibility

**Decision**: Use the OpenAI Python SDK with custom `base_url` parameter pointing to z.ai endpoint.

**Rationale**:
- z.ai API follows OpenAI-compatible format, supporting standard parameters (model, messages, temperature, max_tokens)
- Allows seamless integration with existing OpenAI SDK features including streaming and function calling
- Reduces implementation complexity by leveraging mature, well-tested SDK
- Enables easy migration or multi-provider support in the future

**Implementation**:

```python
from openai import OpenAI

client = OpenAI(
    base_url="https://api.z.ai/api/paas/v4/",
    api_key="your-z-ai-api-key"
)

# Standard chat completion
response = client.chat.completions.create(
    model="glm-4.7",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello!"}
    ],
    temperature=0.7,
    max_tokens=1000
)
```

**Alternatives Considered**:
1. **Direct HTTP requests with `requests` or `httpx`**: More control but requires manual implementation of streaming, retries, and error handling
2. **Z.ai Official Python SDK**: Vendor-specific, less community support, potential lock-in
3. **Third-party aggregators (OpenRouter, liteLLM)**: Additional layer of abstraction, potential latency and reliability concerns

### 1.2 GLM-4.7 Function Calling Support

**Decision**: Use OpenAI-style tool/function calling format with GLM-4.7.

**Confirmation**: GLM-4.7 supports tool calling with both vLLM and SGLang using OpenAI-style tool description format.

**Implementation**:

```python
tools = [
    {
        "type": "function",
        "function": {
            "name": "create_todo",
            "description": "Create a new todo item in the user's todo list",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "The title of the todo item"
                    },
                    "description": {
                        "type": "string",
                        "description": "Detailed description of the todo"
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "Priority level"
                    }
                },
                "required": ["title"]
            }
        }
    }
]

response = client.chat.completions.create(
    model="glm-4.7",
    messages=messages,
    tools=tools,
    tool_choice="auto"
)
```

**Key Features**:
- **Interleaved Thinking**: GLM-4.7 thinks before every response and tool calling
- **Preserved Thinking**: In coding agent scenarios, automatically retains all thinking blocks across multi-turn conversations
- **OpenAI Compatibility**: Standard function calling format works without modification

### 1.3 Authentication Format

**Decision**: Use Bearer token authentication via Authorization header.

**Implementation**:

```python
# Using OpenAI SDK (handles authentication automatically)
client = OpenAI(
    base_url="https://api.z.ai/api/paas/v4/",
    api_key="your-z-ai-api-key"  # Automatically sent as Bearer token
)

# Manual implementation (if needed)
headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}"
}
```

**Security Best Practices**:
- Store API key in environment variables or secure secret management system
- Never commit API keys to version control
- Use `.env` files with `.gitignore` for local development
- Rotate keys regularly and revoke compromised keys immediately

### 1.4 Streaming Response Format

**Decision**: Use `stream=True` parameter with OpenAI SDK to enable SSE streaming.

**Implementation**:

```python
# Streaming implementation
stream = client.chat.completions.create(
    model="glm-4.7",
    messages=messages,
    stream=True,
    tools=tools
)

for chunk in stream:
    if chunk.choices[0].delta.content:
        content = chunk.choices[0].delta.content
        yield f"data: {json.dumps({'type': 'content', 'data': content})}\n\n"

    if chunk.choices[0].delta.tool_calls:
        tool_call = chunk.choices[0].delta.tool_calls[0]
        yield f"data: {json.dumps({'type': 'tool_call', 'data': tool_call.dict()})}\n\n"
```

**Stream Events**:
- `response.created`: Streaming session initiated
- `response.output_text.delta`: Text content chunks
- `response.tool_calls.delta`: Function call chunks
- `response.completed`: Stream finished
- `error`: Error occurred during streaming

**Alternatives Considered**:
1. **Polling**: High latency, increased server load, poor UX
2. **WebSockets**: Over-engineering for unidirectional communication, more complex infrastructure
3. **Long polling**: Better than polling but still inefficient compared to SSE

---

## 2. MCP Tool Design Patterns

### 2.1 Tool Description Best Practices

**Decision**: Use detailed, action-oriented descriptions with JSON Schema validation.

**Rationale**:
- Clear descriptions improve LLM tool selection accuracy
- Domain-aware actions (vs CRUD operations) are easier for agents to understand and chain
- JSON Schema ensures type safety and validation at the protocol level

**Best Practices**:

```python
# Good: Domain-aware, action-oriented
{
    "name": "create_todo",
    "description": "Create a new todo item in the user's todo list with title, description, and priority. Use this when the user wants to add a task or reminder.",
    "parameters": {
        "type": "object",
        "properties": {
            "title": {
                "type": "string",
                "description": "Clear, concise title for the todo item (e.g., 'Buy groceries', 'Finish project report')"
            },
            "description": {
                "type": "string",
                "description": "Optional detailed description with context, steps, or notes"
            },
            "priority": {
                "type": "string",
                "enum": ["low", "medium", "high"],
                "description": "Priority level: 'low' for optional tasks, 'medium' for regular tasks, 'high' for urgent tasks"
            }
        },
        "required": ["title"]
    }
}

# Bad: CRUD-oriented, vague
{
    "name": "insert_todo",
    "description": "Insert todo",
    "parameters": {
        "type": "object",
        "properties": {
            "data": {"type": "object"}
        }
    }
}
```

**Key Principles**:
1. **Action-Oriented Names**: Use verbs that describe the business action (`submit_expense_report`, `approve_leave_request`) not database operations (`insert`, `update`)
2. **Rich Descriptions**: Include context, use cases, and examples
3. **Enum Guidance**: Provide descriptions for enum values explaining when to use each
4. **Examples in Descriptions**: Show expected format in property descriptions

### 2.2 Parameter Schema Design

**Decision**: Keep schemas flat, use strict types, avoid complex JSON Schema keywords.

**Rationale**:
- Flat structures reduce token count and cognitive load for LLMs
- Complex nesting increases latency and parsing errors
- Some platforms (e.g., Azure AI Foundry) only support limited JSON Schema subset

**Implementation Guidelines**:

```python
# Good: Flat, simple schema
{
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "description": {"type": "string"},
        "priority": {
            "type": "string",
            "enum": ["low", "medium", "high"]
        },
        "due_date": {
            "type": "string",
            "format": "date",
            "description": "ISO 8601 date format (YYYY-MM-DD)"
        }
    },
    "required": ["title"]
}

# Bad: Nested, complex schema
{
    "type": "object",
    "properties": {
        "todo": {
            "type": "object",
            "properties": {
                "content": {
                    "oneOf": [
                        {"type": "string"},
                        {
                            "type": "object",
                            "properties": {
                                "text": {"type": "string"},
                                "metadata": {"type": "object"}
                            }
                        }
                    ]
                }
            }
        }
    }
}
```

**Supported Schema Features**:
- Basic types: `string`, `number`, `integer`, `boolean`, `array`, `object`
- `enum` for constrained values
- `required` array for mandatory fields
- `description` for documentation
- Basic `format` validators (date, email, uri)

**Avoid**:
- `oneOf`, `anyOf`, `allOf` (complex unions)
- Deep nesting (max 2 levels recommended)
- Multiple types for a single property
- Complex `pattern` regex (keep simple)

### 2.3 Error Handling in Tool Execution

**Decision**: Use application-level errors (isError flag) for business logic failures, reserve protocol-level errors for JSON-RPC violations.

**Error Categories**:

1. **Protocol-Level Errors** (JSON-RPC 2.0):
   - Malformed JSON
   - Non-existent methods
   - Invalid parameters
   - Return standardized error codes

2. **Application-Level Errors** (Tool execution):
   - Business logic failures
   - External API errors
   - Resource constraints
   - Use `isError` flag in tool responses

**Implementation**:

```python
# Application-level error (returned in tool result)
{
    "toolResult": {
        "toolUseId": "tool_123",
        "isError": true,
        "content": [
            {
                "type": "text",
                "text": "Failed to create todo: Title exceeds maximum length of 200 characters"
            }
        ]
    }
}

# Protocol-level error (JSON-RPC error response)
{
    "jsonrpc": "2.0",
    "id": 1,
    "error": {
        "code": -32602,
        "message": "Invalid params",
        "data": "Missing required parameter: 'title'"
    }
}
```

**Error Handling Strategy**:

```python
async def execute_tool(tool_name: str, parameters: dict):
    try:
        # Validate parameters
        if tool_name == "create_todo":
            if not parameters.get("title"):
                return {
                    "isError": True,
                    "content": "Missing required parameter: title"
                }

            if len(parameters["title"]) > 200:
                return {
                    "isError": True,
                    "content": "Title exceeds maximum length of 200 characters"
                }

        # Execute business logic
        result = await todo_service.create_todo(**parameters)

        return {
            "isError": False,
            "content": f"Successfully created todo: {result.title}"
        }

    except ValidationError as e:
        return {
            "isError": True,
            "content": f"Validation error: {str(e)}"
        }

    except ExternalAPIError as e:
        return {
            "isError": True,
            "content": f"External service error: {str(e)}"
        }

    except Exception as e:
        # Log unexpected errors
        logger.error(f"Unexpected error in {tool_name}: {str(e)}")
        return {
            "isError": True,
            "content": "An unexpected error occurred. Please try again later."
        }
```

**Benefits**:
- LLM can see and potentially handle/retry errors
- Clear separation between protocol and application concerns
- Enables error recovery strategies
- Better debugging and monitoring

---

## 3. Streaming Implementation

### 3.1 FastAPI Server-Sent Events (SSE)

**Decision**: Use `sse-starlette` library for SSE implementation in FastAPI.

**Rationale**:
- Purpose-built for Starlette/FastAPI applications
- Clean API with `EventSourceResponse`
- Supports async generators
- Active maintenance and community support
- Simple integration with existing FastAPI routes

**Implementation**:

```python
from sse_starlette.sse import EventSourceResponse
from fastapi import FastAPI, Depends
from typing import AsyncGenerator
import asyncio
import json

app = FastAPI()

async def chat_stream(
    message: str,
    conversation_id: str,
    user_id: str
) -> AsyncGenerator[str, None]:
    """Generate SSE stream for chat responses."""

    # Initialize OpenAI client
    client = OpenAI(
        base_url="https://api.z.ai/api/paas/v4/",
        api_key=settings.ZAI_API_KEY
    )

    # Get conversation history
    messages = await get_conversation_history(conversation_id)
    messages.append({"role": "user", "content": message})

    # Start streaming
    stream = client.chat.completions.create(
        model="glm-4.7",
        messages=messages,
        stream=True,
        tools=get_tool_definitions()
    )

    try:
        for chunk in stream:
            # Text content
            if chunk.choices[0].delta.content:
                yield {
                    "event": "message",
                    "data": json.dumps({
                        "type": "content",
                        "content": chunk.choices[0].delta.content
                    })
                }

            # Tool calls
            if chunk.choices[0].delta.tool_calls:
                tool_call = chunk.choices[0].delta.tool_calls[0]
                yield {
                    "event": "tool_call",
                    "data": json.dumps({
                        "type": "tool_call",
                        "id": tool_call.id,
                        "name": tool_call.function.name,
                        "arguments": tool_call.function.arguments
                    })
                }

            # Finish reason
            if chunk.choices[0].finish_reason:
                yield {
                    "event": "done",
                    "data": json.dumps({
                        "finish_reason": chunk.choices[0].finish_reason
                    })
                }

    except Exception as e:
        yield {
            "event": "error",
            "data": json.dumps({
                "error": str(e),
                "type": type(e).__name__
            })
        }

    finally:
        # Cleanup
        await save_conversation_history(conversation_id, messages)

@app.post("/api/chat/stream")
async def stream_chat(
    request: ChatRequest,
    user: User = Depends(get_current_user)
):
    """Stream chat responses via SSE."""

    return EventSourceResponse(
        chat_stream(
            message=request.message,
            conversation_id=request.conversation_id,
            user_id=user.id
        )
    )
```

**SSE Event Format**:

```
event: message
data: {"type": "content", "content": "Hello"}

event: tool_call
data: {"type": "tool_call", "id": "call_123", "name": "create_todo", "arguments": "{\"title\":\"Test\"}"}

event: done
data: {"finish_reason": "stop"}
```

**Alternatives Considered**:

| Library | Pros | Cons | Decision |
|---------|------|------|----------|
| **sse-starlette** | Built for Starlette/FastAPI, clean API, async support | None significant | ✅ **Selected** |
| **fastapi-sse** | Simple, Pydantic model support | Less mature, smaller community | ❌ |
| **StreamingResponse** | Built-in FastAPI, no dependencies | Manual SSE formatting, more boilerplate | ❌ |
| **Custom implementation** | Full control | High maintenance, error-prone | ❌ |

### 3.2 OpenAI SDK Streaming with Custom Endpoints

**Decision**: Use OpenAI SDK's native streaming with custom `base_url`.

**Implementation**:

```python
from openai import OpenAI

client = OpenAI(
    base_url="https://api.z.ai/api/paas/v4/",
    api_key=settings.ZAI_API_KEY
)

# Streaming chat completion
stream = client.chat.completions.create(
    model="glm-4.7",
    messages=messages,
    stream=True,
    tools=tools,
    temperature=0.7,
    max_tokens=2000
)

# Iterate over chunks
for chunk in stream:
    # Handle different chunk types
    if chunk.choices[0].delta.content:
        # Text content
        yield chunk.choices[0].delta.content

    if chunk.choices[0].delta.tool_calls:
        # Tool call
        yield chunk.choices[0].delta.tool_calls

    if chunk.choices[0].finish_reason:
        # Stream complete
        break
```

**Chunk Structure**:

```python
# Text chunk
{
    "id": "chatcmpl-123",
    "object": "chat.completion.chunk",
    "created": 1677652288,
    "model": "glm-4.7",
    "choices": [{
        "index": 0,
        "delta": {
            "content": "Hello"
        },
        "finish_reason": null
    }]
}

# Tool call chunk
{
    "choices": [{
        "delta": {
            "tool_calls": [{
                "id": "call_123",
                "type": "function",
                "function": {
                    "name": "create_todo",
                    "arguments": "{\"title\":"
                }
            }]
        }
    }]
}

# Final chunk
{
    "choices": [{
        "delta": {},
        "finish_reason": "stop"
    }]
}
```

### 3.3 Frontend eventsource-parser

**Decision**: Use `eventsource-parser` npm package for frontend SSE parsing.

**Rationale**:
- Streaming, source-agnostic parser for modern JavaScript
- Works with `fetch` API (no native EventSource limitations)
- Supports custom headers (for authentication)
- Transform stream support for modern APIs
- Active maintenance and TypeScript support

**Implementation**:

```typescript
import { createParser, ParsedEvent, ReconnectInterval } from 'eventsource-parser';

interface ChatMessage {
  type: 'content' | 'tool_call' | 'error';
  content?: string;
  tool_call?: {
    id: string;
    name: string;
    arguments: string;
  };
  error?: string;
}

async function streamChat(
  message: string,
  conversationId: string,
  onMessage: (message: ChatMessage) => void,
  onError: (error: Error) => void
): Promise<void> {
  const token = localStorage.getItem('auth_token');

  try {
    const response = await fetch('/api/chat/stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        message,
        conversation_id: conversationId
      })
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    if (!response.body) {
      throw new Error('Response body is null');
    }

    const parser = createParser((event: ParsedEvent | ReconnectInterval) => {
      if (event.type === 'event') {
        try {
          const data = JSON.parse(event.data);
          onMessage(data);
        } catch (e) {
          console.error('Failed to parse event data:', e);
        }
      }
    });

    // Process stream
    const reader = response.body.getReader();
    const decoder = new TextDecoder();

    while (true) {
      const { done, value } = await reader.read();

      if (done) break;

      const chunk = decoder.decode(value, { stream: true });
      parser.feed(chunk);
    }
  } catch (error) {
    onError(error instanceof Error ? error : new Error('Unknown error'));
  }
}

// Usage in React component
function ChatComponent() {
  const [messages, setMessages] = useState<string[]>([]);
  const [currentMessage, setCurrentMessage] = useState<string>('');

  const handleSend = async (message: string) => {
    setCurrentMessage('');

    await streamChat(
      message,
      'conversation_123',
      (msg) => {
        if (msg.type === 'content') {
          setCurrentMessage(prev => prev + msg.content);
        } else if (msg.type === 'tool_call') {
          console.log('Tool called:', msg.tool_call);
        }
      },
      (error) => {
        console.error('Stream error:', error);
      }
    );

    // Save complete message
    setMessages(prev => [...prev, currentMessage]);
  };

  return (
    <div>
      {messages.map((msg, i) => (
        <div key={i}>{msg}</div>
      ))}
      <div>{currentMessage}</div>
    </div>
  );
}
```

**Transform Stream Approach** (Modern API):

```typescript
import { EventSourceParserStream } from 'eventsource-parser/stream';

async function streamChatModern(
  message: string,
  conversationId: string,
  onMessage: (message: ChatMessage) => void
) {
  const response = await fetch('/api/chat/stream', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({ message, conversation_id: conversationId })
  });

  const stream = response.body
    .pipeThrough(new TextDecoderStream())
    .pipeThrough(new EventSourceParserStream());

  for await (const event of stream) {
    if (event.type === 'event') {
      const data = JSON.parse(event.data);
      onMessage(data);
    }
  }
}
```

**Alternatives Considered**:

| Approach | Pros | Cons | Decision |
|----------|------|------|----------|
| **eventsource-parser** | Flexible, fetch API support, custom headers | Manual stream handling | ✅ **Selected** |
| **Native EventSource** | Built-in, simple | No custom headers, limited error handling | ❌ |
| **sse.js polyfill** | EventSource API compatible | Less modern, larger bundle | ❌ |
| **Manual parsing** | Full control | Error-prone, high maintenance | ❌ |

---

## 4. Rate Limiting for FastAPI

### 4.1 Library Comparison

**Decision**: Use **SlowAPI** with Redis backend for production.

**Rationale**:
- Most mature and widely adopted rate limiting solution for FastAPI
- Decorator-based API is clean and intuitive
- Supports multiple storage backends (in-memory, Redis, Memcached)
- Token bucket algorithm prevents 30-50% unnecessary 429s compared to fixed window
- Active maintenance with 2025-2026 updates
- Production-proven with good performance characteristics

**Comparison Matrix**:

| Feature | SlowAPI | FastAPI-Limiter | Custom Middleware | Decision |
|---------|---------|-----------------|-------------------|----------|
| **Ease of Use** | ⭐⭐⭐⭐⭐ Decorator-based | ⭐⭐⭐⭐ Dependency-based | ⭐⭐ Manual | ✅ SlowAPI |
| **Flexibility** | ⭐⭐⭐⭐ Multiple backends | ⭐⭐⭐ Redis required | ⭐⭐⭐⭐⭐ Full control | ✅ SlowAPI |
| **Performance** | ⭐⭐⭐⭐ Optimized | ⭐⭐⭐⭐ Good | ⭐⭐⭐ Varies | ✅ Tie |
| **Redis Support** | ⭐⭐⭐⭐⭐ Built-in | ⭐⭐⭐⭐⭐ Required | ⭐⭐⭐ Manual | ✅ Both |
| **Token Bucket** | ⭐⭐⭐⭐⭐ Supported | ⭐⭐⭐ Limited | ⭐⭐⭐⭐ Possible | ✅ SlowAPI |
| **Maturity** | ⭐⭐⭐⭐⭐ Very mature | ⭐⭐⭐ Growing | ⭐⭐ N/A | ✅ SlowAPI |
| **Community** | ⭐⭐⭐⭐⭐ Large | ⭐⭐⭐ Medium | ⭐ N/A | ✅ SlowAPI |

### 4.2 Per-User Rate Limiting Implementation

**Decision**: Use Redis-backed token bucket with per-user keys.

**Implementation**:

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import FastAPI, Request, Depends
from redis import Redis
import os

# Initialize Redis connection
redis_client = Redis(
    host=os.getenv('REDIS_HOST', 'localhost'),
    port=int(os.getenv('REDIS_PORT', 6379)),
    db=0,
    decode_responses=True
)

# Custom key function for per-user rate limiting
def get_user_id(request: Request) -> str:
    """Extract user ID from JWT token for rate limiting."""
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if token:
            # Decode JWT and extract user_id
            payload = decode_jwt(token)
            return f"user:{payload['user_id']}"
        else:
            # Fall back to IP address for unauthenticated requests
            return f"ip:{get_remote_address(request)}"
    except Exception:
        return f"ip:{get_remote_address(request)}"

# Initialize limiter with custom key function
limiter = Limiter(
    key_func=get_user_id,
    storage_uri=f"redis://{os.getenv('REDIS_HOST', 'localhost')}:6379"
)

app = FastAPI()
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Apply rate limits to endpoints
@app.post("/api/chat")
@limiter.limit("20/minute")  # 20 requests per minute per user
async def create_chat(
    request: Request,
    chat_request: ChatRequest,
    user: User = Depends(get_current_user)
):
    """Create a new chat message with rate limiting."""
    return await chat_service.create_message(user.id, chat_request)

@app.post("/api/chat/stream")
@limiter.limit("10/minute")  # Lower limit for streaming (more resource intensive)
async def stream_chat(
    request: Request,
    chat_request: ChatRequest,
    user: User = Depends(get_current_user)
):
    """Stream chat responses with rate limiting."""
    return EventSourceResponse(
        chat_stream(chat_request.message, user.id)
    )

# Different limits for different user tiers
@app.post("/api/chat/premium")
@limiter.limit("100/minute")  # Higher limit for premium users
async def premium_chat(
    request: Request,
    chat_request: ChatRequest,
    user: User = Depends(get_premium_user)
):
    """Premium chat endpoint with higher rate limits."""
    return await chat_service.create_message(user.id, chat_request)

# Global application-wide rate limit
@app.middleware("http")
@limiter.limit("1000/minute")  # Global limit across all users
async def global_rate_limit(request: Request, call_next):
    response = await call_next(request)
    return response
```

**Rate Limit Strategies by User Tier**:

```python
from enum import Enum

class UserTier(str, Enum):
    FREE = "free"
    BASIC = "basic"
    PREMIUM = "premium"
    ENTERPRISE = "enterprise"

RATE_LIMITS = {
    UserTier.FREE: {
        "chat": "10/minute",
        "stream": "5/minute",
        "daily_tokens": 10000
    },
    UserTier.BASIC: {
        "chat": "30/minute",
        "stream": "15/minute",
        "daily_tokens": 50000
    },
    UserTier.PREMIUM: {
        "chat": "100/minute",
        "stream": "50/minute",
        "daily_tokens": 200000
    },
    UserTier.ENTERPRISE: {
        "chat": "unlimited",
        "stream": "unlimited",
        "daily_tokens": "unlimited"
    }
}

def get_rate_limit_for_user(user: User, endpoint: str) -> str:
    """Get rate limit string for user's tier."""
    tier_limits = RATE_LIMITS.get(user.tier, RATE_LIMITS[UserTier.FREE])
    return tier_limits.get(endpoint, "10/minute")

@app.post("/api/chat")
async def create_chat(
    request: Request,
    chat_request: ChatRequest,
    user: User = Depends(get_current_user)
):
    """Chat endpoint with dynamic rate limiting based on user tier."""
    rate_limit = get_rate_limit_for_user(user, "chat")

    # Apply dynamic rate limit
    limiter.limit(rate_limit)(lambda: None)()

    return await chat_service.create_message(user.id, chat_request)
```

### 4.3 Redis vs In-Memory Trade-offs

**Decision**: Use Redis for production, in-memory for development/testing.

**Trade-off Analysis**:

| Aspect | Redis | In-Memory | Decision |
|--------|-------|-----------|----------|
| **Distributed Systems** | ⭐⭐⭐⭐⭐ Shared state across instances | ⭐ Isolated per instance | ✅ **Redis for production** |
| **Persistence** | ⭐⭐⭐⭐⭐ Survives restarts | ⭐ Lost on restart | ✅ **Redis** |
| **Performance** | ⭐⭐⭐⭐ Network latency (1-2ms) | ⭐⭐⭐⭐⭐ Instant access | ⭐ Negligible difference |
| **Scalability** | ⭐⭐⭐⭐⭐ Handles millions of keys | ⭐⭐⭐ Limited by RAM | ✅ **Redis** |
| **Complexity** | ⭐⭐ Requires Redis server | ⭐⭐⭐⭐⭐ Zero dependencies | ✅ **In-memory for dev** |
| **Cost** | ⭐⭐⭐ Redis hosting costs | ⭐⭐⭐⭐⭐ Free | ⭐ Minimal Redis costs |
| **Debugging** | ⭐⭐⭐ Can inspect Redis keys | ⭐⭐⭐⭐ Direct memory access | ⭐ Tie |

**Implementation with Environment-Based Selection**:

```python
import os
from slowapi import Limiter
from slowapi.util import get_remote_address

def create_limiter():
    """Create limiter with appropriate storage backend."""

    if os.getenv('ENVIRONMENT') == 'production':
        # Production: Use Redis
        redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379')
        return Limiter(
            key_func=get_user_id,
            storage_uri=redis_url,
            strategy="moving-window"  # More accurate than fixed window
        )
    else:
        # Development/Testing: Use in-memory
        return Limiter(
            key_func=get_user_id,
            default_limits=["100/minute"]
        )

limiter = create_limiter()
```

**Redis Configuration for Production**:

```python
from redis import Redis
from redis.sentinel import Sentinel
from redis.cluster import RedisCluster

# Option 1: Single Redis instance (small scale)
redis_client = Redis(
    host=os.getenv('REDIS_HOST'),
    port=int(os.getenv('REDIS_PORT', 6379)),
    password=os.getenv('REDIS_PASSWORD'),
    db=0,
    socket_timeout=5,
    socket_connect_timeout=5,
    retry_on_timeout=True,
    health_check_interval=30
)

# Option 2: Redis Sentinel (high availability)
sentinel = Sentinel(
    [('sentinel1', 26379), ('sentinel2', 26379), ('sentinel3', 26379)],
    socket_timeout=5
)
redis_client = sentinel.master_for('mymaster', socket_timeout=5)

# Option 3: Redis Cluster (high scale)
redis_client = RedisCluster(
    startup_nodes=[
        {"host": "cluster1", "port": 6379},
        {"host": "cluster2", "port": 6379},
        {"host": "cluster3", "port": 6379}
    ],
    decode_responses=True,
    skip_full_coverage_check=True
)
```

**Monitoring and Alerting**:

```python
from prometheus_client import Counter, Histogram

# Metrics
rate_limit_hits = Counter(
    'rate_limit_hits_total',
    'Total number of rate limit hits',
    ['user_tier', 'endpoint']
)

rate_limit_exceeded = Counter(
    'rate_limit_exceeded_total',
    'Total number of rate limit exceeded events',
    ['user_tier', 'endpoint']
)

# Custom exception handler with metrics
@app.exception_handler(RateLimitExceeded)
async def custom_rate_limit_handler(request: Request, exc: RateLimitExceeded):
    # Extract user info
    user = getattr(request.state, 'user', None)
    tier = user.tier if user else 'anonymous'

    # Record metrics
    rate_limit_exceeded.labels(
        user_tier=tier,
        endpoint=request.url.path
    ).inc()

    # Log for monitoring
    logger.warning(
        f"Rate limit exceeded: user_id={user.id if user else 'anonymous'}, "
        f"tier={tier}, endpoint={request.url.path}, ip={get_remote_address(request)}"
    )

    return JSONResponse(
        status_code=429,
        content={
            "error": "rate_limit_exceeded",
            "message": "Too many requests. Please slow down.",
            "retry_after": exc.retry_after
        },
        headers={
            "Retry-After": str(exc.retry_after)
        }
    )
```

---

## Summary of Decisions

| Component | Decision | Primary Rationale |
|-----------|----------|-------------------|
| **LLM API Integration** | OpenAI SDK + z.ai endpoint | OpenAI compatibility, mature SDK, future flexibility |
| **Function Calling** | OpenAI-style tools format | Native GLM-4.7 support, standard format |
| **Authentication** | Bearer token via Authorization header | Industry standard, SDK support |
| **Backend Streaming** | sse-starlette + OpenAI streaming | Purpose-built for FastAPI, clean API |
| **Frontend Streaming** | eventsource-parser | Fetch API support, custom headers, modern |
| **MCP Tool Design** | Flat schemas, action-oriented names | LLM comprehension, reduced latency |
| **Error Handling** | Application-level with isError flag | LLM visibility, recovery capability |
| **Rate Limiting** | SlowAPI + Redis | Mature, token bucket, distributed support |
| **Storage Backend** | Redis (prod), in-memory (dev) | Shared state, persistence, scalability |

---

## References and Sources

### Z.AI API Integration
- [GLM-4.7 Overview - Z.AI Developer Document](https://docs.z.ai/guides/llm/glm-4.7)
- [Z.AI API Introduction](https://docs.z.ai/api-reference/introduction)
- [How to Access the GLM-4.7 API in 2026](https://apidog.com/blog/glm-4-7-api/)
- [GLM-4.7 on OpenRouter](https://openrouter.ai/z-ai/glm-4.7)

### MCP Tool Design
- [Model Context Protocol Specification](https://modelcontextprotocol.io/specification/2025-11-25)
- [MCP Architecture Patterns](https://developer.ibm.com/articles/mcp-architecture-patterns-ai-systems/)
- [MCP Tools Concept Documentation](https://modelcontextprotocol.info/docs/concepts/tools/)
- [MCP Best Practices](https://oshea00.github.io/posts/mcp-practices/)
- [MCP Tool Schema Guide](https://www.merge.dev/blog/mcp-tool-schema)
- [Error Handling in MCP Servers](https://mcpcat.io/guides/error-handling-custom-mcp-servers/)

### Streaming Implementation
- [Implementing SSE with FastAPI by Mahdi Jafari](https://mahdijafaridev.medium.com/implementing-server-sent-events-sse-with-fastapi-real-time-updates-made-simple-6492f8bfc154)
- [sse-starlette PyPI Package](https://pypi.org/project/sse-starlette/)
- [OpenAI Streaming API Guide](https://platform.openai.com/docs/guides/streaming-responses)
- [eventsource-parser on GitHub](https://github.com/rexxars/eventsource-parser)
- [Using Server-Sent Events - MDN Web Docs](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events)

### Rate Limiting
- [SlowAPI GitHub Repository](https://github.com/laurentS/slowapi)
- [Implementing Rate Limiter with FastAPI and Redis](https://bryananthonio.com/blog/implementing-rate-limiter-fastapi-redis/)
- [Rate Limiting with FastAPI: An In-Depth Guide](https://thedkpatel.medium.com/rate-limiting-with-fastapi-an-in-depth-guide-c4d64a776b83)
- [Using SlowAPI in FastAPI (Jan 2026)](https://shiladityamajumder.medium.com/using-slowapi-in-fastapi-mastering-rate-limiting-like-a-pro-19044cb6062b)
- [API Rate Limiting in Python 2025](https://johal.in/api-rate-limiting-in-python-fastapi-middleware-for-scalable-endpoints-2025/)

---

**End of Research Document**
