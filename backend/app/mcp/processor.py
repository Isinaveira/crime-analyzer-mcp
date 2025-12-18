import requests
import json
import datetime
import logging
from app.mcp.tools import TOOLS_DEFINITIONS, AVAILABLE_TOOLS

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.1:latest" 

async def process_chat_message(user_message: str, history: list = []):
    # 1. Define System Prompt with Current Date
    current_date = datetime.datetime.now().strftime("%Y-%m-%d")
    system_prompt = {
        "role": "system", 
        "content": f"""You are an expert NYPD Crime Data Analyst. 
        Today is {current_date}.
        
        TOOLS:
        You have access to tools to query the crime database. 
        - use 'get_recent_crimes' for recent events.
        - use 'count_crimes' for statistics.
        
        RULES:
        1. ALWAYS use the available tools when asked about data.
        2. Do NOT output JSON text in your response. Use the tool calling mechanism provided.
        3. If the tool returns data, summarize it for the user.
        4. Do NOT hallucinate data.
        """
    }
    
    # 2. Construct Messages
    # Ensure system prompt is first
    messages = [system_prompt] + history + [{"role": "user", "content": user_message}]
    
    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "tools": TOOLS_DEFINITIONS,
        "stream": False
    }
    
    logger.info(f"\n[LLM REQUEST] Sending to {MODEL_NAME}...")
    
    try:
        response = requests.post(OLLAMA_URL, json=payload)
        response.raise_for_status()
        result = response.json()
        
        message = result.get("message", {})
        logger.info(f"[LLM RESPONSE] Role: {message.get('role')}, Content: {message.get('content')}")
        
        # Check for tool calls (Native)
        if message.get("tool_calls"):
            logger.info(f"🛠️  [TOOL DETECTED] {len(message['tool_calls'])} calls found.")
            messages.append(message)
            return await execute_tool_calls(message["tool_calls"], messages, payload)
            
        # Fallback: Check for JSON tool calls in text
        content = message.get("content", "")
        if "{" in content and "name" in content and "parameters" in content:
            logger.warning("⚠️  [FALLBACK] JSON tool call detected in text. Parsing...")
            try:
                # Extract JSON from content (naive approach: find first { and last })
                start = content.find("{")
                end = content.rfind("}") + 1
                json_str = content[start:end]
                tool_data = json.loads(json_str)
                
                if "name" in tool_data and "parameters" in tool_data:
                    # Construct a fake tool_call object
                    fake_tool_call = {
                        "function": {
                            "name": tool_data["name"],
                            "arguments": tool_data["parameters"] 
                        }
                    }
                    logger.info(f"   -> Parsed Fallback Tool: {fake_tool_call['function']['name']}")
                    return await execute_tool_calls([fake_tool_call], messages, payload)
            except Exception as e:
                logger.error(f"   ❌ Fallback Parsing Failed: {e}")

        logger.info("[NO TOOLS USED] Model returned direct response.")
        return content
            
    except Exception as e:
        logger.error(f"❌ Error calling Ollama: {e}")
        return f"Error interno: {str(e)}"

async def execute_tool_calls(tool_calls, messages, payload):
    for tool_call in tool_calls:
        function_name = tool_call["function"]["name"]
        arguments = tool_call["function"]["arguments"]
        
        logger.info(f"   -> Executing: {function_name} | Args: {arguments}")
        
        if function_name in AVAILABLE_TOOLS:
            tool_func = AVAILABLE_TOOLS[function_name]
            try:
                # Handle arguments: if string, parse it. If dict, use as is.
                if isinstance(arguments, str):
                    arguments = json.loads(arguments)
                
                tool_result = await tool_func(**arguments)
                logger.info(f"   <- Result: {str(tool_result)[:100]}...") 
            except Exception as tool_err:
                logger.error(f"   ❌ Tool Error: {tool_err}")
                tool_result = {"error": str(tool_err)}
            
            messages.append({
                "role": "tool",
                "content": json.dumps(tool_result, default=str),
                "name": function_name
            })
        else:
            logger.warning(f"   ⚠️  Unknown tool: {function_name}")
    
    logger.info(f"[LLM FOLLOW-UP] Sending tool results back to model...")
    payload["messages"] = messages
    if "tools" in payload:
        del payload["tools"]
    
    final_response = requests.post(OLLAMA_URL, json=payload)
    final_response.raise_for_status()
    final_result = final_response.json()
    final_content = final_result.get("message", {}).get("content")
    logger.info(f"[LLM FINAL RESPONSE] {final_content[:100]}...")
    return final_content
