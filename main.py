import argparse
import os
import sys
import time
from dotenv import load_dotenv
from openai import OpenAI, RateLimitError
from config import MAX_ITERATIONS
from call_function import available_functions, call_function
from prompts import system_prompt




def main():
    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if api_key is None:
        raise RuntimeError("api key is not found")

    client = OpenAI(
        base_url="https://integrate.api.nvidia.com/v1",
        api_key=api_key,
    )

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.user_prompt},
    ]

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")

    for _ in range(MAX_ITERATIONS):
        stream = None
        for attempt in range(5):
            try:
                stream = client.chat.completions.create(
                    model="nvidia/nemotron-3-ultra-550b-a55b",
                    messages=messages,
                    tools=available_functions,
                    temperature=1,
                    top_p=0.95,
                    max_tokens=16384,
                    extra_body={"chat_template_kwargs":{"enable_thinking":True}},
                    stream=True,
                    stream_options={"include_usage": True},
                )
                break
            except RateLimitError:
                if attempt == 4:
                    raise
                sleep_time = 2 * (attempt + 1)
                if args.verbose:
                    print(f"Rate limited (429), retrying in {sleep_time}s...")
                time.sleep(sleep_time)

        if stream is None:
            raise RuntimeError("Failed to get a response from the model")

        content_parts = []
        tool_calls_by_index = {}
        usage = None

        for chunk in stream:
            if getattr(chunk, "usage", None) is not None:
                usage = chunk.usage

            if not chunk.choices:
                continue
            
            delta = chunk.choices[0].delta

            reasoning = getattr(delta, "reasoning_content", None)
            if reasoning:   
                print(reasoning, end="", flush = True)

            if delta.content is not None:
                content_parts.append(delta.content)
                print(delta.content, end="", flush = True)

            if delta.tool_calls:
                for tc_delta in delta.tool_calls:
                    idx = tc_delta.index
                    entry = tool_calls_by_index.setdefault(
                        idx,
                        {
                            "id": "",
                            "type": "function",
                            "function": {"name": "", "arguments": ""},
                        },
                    )
                    if tc_delta.id:
                        entry["id"] += tc_delta.id
                    if tc_delta.type:
                        entry["type"] = tc_delta.type
                    if tc_delta.function:
                        if tc_delta.function.name:
                            entry["function"]["name"] += tc_delta.function.name
                        if tc_delta.function.arguments:
                            entry["function"]["arguments"] += tc_delta.function.arguments
        print()


        if usage is None:
            raise RuntimeError("response usage info is missing")

        if args.verbose:
            print(f"Prompt tokens: {usage.prompt_tokens}")
            print(f"Response tokens: {usage.completion_tokens}")
        
        full_content = "".join(content_parts) or None
        tool_calls = [
            tool_calls_by_index[i] for i in sorted(tool_calls_by_index.keys())
        ]

        assistant_message = {
            "role": "assistant",
            "content": full_content,    
        }
        if tool_calls:
            assistant_message["tool_calls"] = tool_calls

        messages.append(assistant_message)


        if tool_calls:
            for tool_call in tool_calls:
                if tool_call["type"] != "function":
                    continue
                result_message = call_function(tool_call, verbose=args.verbose)
                if not result_message.get("content"):
                    raise RuntimeError(
                        f"Empty function response for {tool_call['function']['name']}"
                    )
                if args.verbose:
                    print(f"-> {result_message['content']}")
                messages.append(result_message)
        else:
            return

    print(
        f"Error: Reached maximum iterations ({MAX_ITERATIONS}) without a final response.",
        file=sys.stderr,
    )
    sys.exit(1)


if __name__ == "__main__":
    main()