import sys
from urllib.request import Request, urlopen

endpoint = "http://127.0.0.1:8000/mcp"
version = "2025-11-25"


def post(url, data, headers):
    request = Request(url, json.dumps(data).encode(), {"Content-Type": "application/json", **headers})
    with urlopen(request, timeout=180) as response:
        if response.status != 202:
            return json.load(response)


def rpc(method, number=None, **params):
    headers = {"Accept": "application/json, text/event-stream"}
    if method != "initialize":
        headers["MCP-Protocol-Version"] = version
    message = dict(jsonrpc="2.0", method=method, params=params)
    if number is not None:
        message["id"] = number
    response = post(endpoint, message, headers)
    if response:
        return response["result"]


def chat(messages, tools):
    data = dict(model="mistral:latest", messages=messages,
                stream=False, options={"temperature": 0, "num_ctx": 4096})
    if tools:
        data["format"] = {
            "type": "object",
            "properties": {
                "name": {"type": "string", "enum": [t["name"] for t in tools]},
                "arguments": {"anyOf": [t["inputSchema"] for t in tools]},
            },
            "required": ["name", "arguments"],
        }
    return post("http://127.0.0.1:11434/api/chat", data, {})["message"]


def ask(question):
    info = rpc("initialize", 1, protocolVersion=version, capabilities={},
               clientInfo={"name": "ClubChat", "version": "1.0"})
    if info["protocolVersion"] != version:
        raise ValueError(info)
    rpc("notifications/initialized")
    tools = rpc("tools/list", 2)["tools"]
    print("Пользователь:", question)
    request = [
        {"role": "system", "content": "choose the best tool for the question. return JSON with name and arguments. preserve the identifier exactly. tools: " + json.dumps(tools, ensure_ascii=False)},
        {"role": "user", "content": question},
    ]
    function = json.loads(chat(request, tools)["content"])
    print("tools/call:", json.dumps(function, ensure_ascii=False))
    result = rpc("tools/call", 3, **function)
    print("Результат:", json.dumps(result, ensure_ascii=False))
    messages = [
        {"role": "system", "content": "ответь только номером аудитории. скопируй результат инструмента дословно, сохраняя кириллицу. ничего не добавляй."},
        {"role": "user", "content": question + "\nрезультат инструмента (номер аудитории): " + result["content"][0]["text"]},
    ]
    print("Ассистент:", chat(messages, [])["content"])


if __name__ == "__main__":
    ask(sys.argv[1] if len(sys.argv) > 1 else "где встречается клуб с идентификатором orbit?")
