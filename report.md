# дз 5

решено на **10**, всё запускал локально у себя на маке

## на 4 — ping

сначала запустил сервер из корня проекта через `.venv/bin/python starter/server.py`. в `initialize` передал версию `2025-11-25`, сервер вернул ту же. потом отправил `notifications/initialized` без `id` и получил 202 с пустым телом

чтобы понять что передавать в `ping`, посмотрел на `inputSchema` в ответе на `tools/list`. там тип `object`, в `properties` пусто и `required` нет. то есть можно просто передать `{}` в `arguments`. так и сделал, получил `pong`

~~~console
$ curl -siS http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' --data '{"jsonrpc":"2.0","method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"hw5","version":"1.0"}},"id":1}'
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 15:55:36 GMT
server: uvicorn
content-type: application/json
content-length: 275

{"jsonrpc":"2.0","id":1,"result":{"capabilities":{"prompts":{"listChanged":false},"resources":{"listChanged":false,"subscribe":false},"tools":{"listChanged":false}},"protocolVersion":"2025-11-25","serverInfo":{"name":"Клубное расписание","version":"0.1.0"}}}
~~~

~~~console
$ curl -siS http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"notifications/initialized","params":{}}'
HTTP/1.1 202 Accepted
date: Sun, 20 Dec 2026 15:55:36 GMT
server: uvicorn
content-type: application/json
content-length: 0
~~~

~~~console
$ curl -siS http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"tools/list","params":{},"id":2}'
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 15:55:36 GMT
server: uvicorn
content-type: application/json
content-length: 334

{"jsonrpc":"2.0","id":2,"result":{"tools":[{"description":"Проверить связь с сервером","inputSchema":{"properties":{},"type":"object","title":"pingArguments"},"name":"ping","outputSchema":{"properties":{"result":{"title":"Result","type":"string"}},"required":["result"],"type":"object","title":"pingOutput"}}]}}
~~~

~~~console
$ curl -siS http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"tools/call","params":{"name":"ping","arguments":{}},"id":3}'
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 15:55:36 GMT
server: uvicorn
content-type: application/json
content-length: 131

{"jsonrpc":"2.0","id":3,"result":{"content":[{"text":"pong","type":"text"}],"isError":false,"structuredContent":{"result":"pong"}}}
~~~

## на 6 — поиск аудитории

в [tools.py](starter/tools.py) просто прохожусь по расписанию и сравниваю `club_id` с тем, что передали. если совпало, сразу возвращаю `room`. если дошёл до конца и ничего не нашёл, возвращаю «Клуб не найден». в [server.py](starter/server.py) добавил функцию рядом с `ping`

~~~console
$ (cd starter && ../.venv/bin/python -m unittest discover -s tests -v)
test_all_clubs (test_lookup.LookupTests.test_all_clubs) ... ok
test_lookup_is_case_sensitive (test_lookup.LookupTests.test_lookup_is_case_sensitive) ... ok
test_unknown_club (test_lookup.LookupTests.test_unknown_club) ... ok
test_ping (test_ping.PingTests.test_ping) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.000s

OK
~~~

перезапустил сервер и проверил что в `tools/list` теперь есть и `ping`, и `lookup_club_room`. у поиска один обязательный аргумент — строка `club_id`. для `orbit` получил `Б-204`, а для `ORBIT` уже `Клуб не найден`, потому что регистр я не менял. в обоих случаях `isError` равен `false`

~~~console
$ curl -siS http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' --data '{"jsonrpc":"2.0","method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"hw5","version":"1.0"}},"id":1}'
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 15:55:48 GMT
server: uvicorn
content-type: application/json
content-length: 275

{"jsonrpc":"2.0","id":1,"result":{"capabilities":{"prompts":{"listChanged":false},"resources":{"listChanged":false,"subscribe":false},"tools":{"listChanged":false}},"protocolVersion":"2025-11-25","serverInfo":{"name":"Клубное расписание","version":"0.1.0"}}}
~~~

~~~console
$ curl -siS http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"notifications/initialized","params":{}}'
HTTP/1.1 202 Accepted
date: Sun, 20 Dec 2026 15:55:48 GMT
server: uvicorn
content-type: application/json
content-length: 0
~~~

~~~console
$ curl -siS http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"tools/list","params":{},"id":2}'
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 15:55:48 GMT
server: uvicorn
content-type: application/json
content-length: 767

{"jsonrpc":"2.0","id":2,"result":{"tools":[{"description":"Проверить связь с сервером","inputSchema":{"properties":{},"type":"object","title":"pingArguments"},"name":"ping","outputSchema":{"properties":{"result":{"title":"Result","type":"string"}},"required":["result"],"type":"object","title":"pingOutput"}},{"description":"Найти аудиторию клуба по точному идентификатору","inputSchema":{"properties":{"club_id":{"title":"Club Id","type":"string"}},"required":["club_id"],"type":"object","title":"lookup_club_roomArguments"},"name":"lookup_club_room","outputSchema":{"properties":{"result":{"title":"Result","type":"string"}},"required":["result"],"type":"object","title":"lookup_club_roomOutput"}}]}}
~~~

~~~console
$ curl -siS http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"tools/call","params":{"name":"lookup_club_room","arguments":{"club_id":"orbit"}},"id":3}'
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 15:55:48 GMT
server: uvicorn
content-type: application/json
content-length: 135

{"jsonrpc":"2.0","id":3,"result":{"content":[{"text":"Б-204","type":"text"}],"isError":false,"structuredContent":{"result":"Б-204"}}}
~~~

~~~console
$ curl -siS http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"tools/call","params":{"name":"lookup_club_room","arguments":{"club_id":"ORBIT"}},"id":4}'
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 15:55:48 GMT
server: uvicorn
content-type: application/json
content-length: 175

{"jsonrpc":"2.0","id":4,"result":{"content":[{"text":"Клуб не найден","type":"text"}],"isError":false,"structuredContent":{"result":"Клуб не найден"}}}
~~~

## на 8 — docker

тут тоже всё делал на ноутбуке через docker desktop. в [Dockerfile](starter/Dockerfile) указал `0.0.0.0:8000`, чтобы до сервера можно было достучаться снаружи контейнера. на самом маке пробросил порт только на `127.0.0.1:8000`

~~~sh
docker build -t hw5-clubs:local starter
docker run --rm -d --name hw5-clubs -p 127.0.0.1:8000:8000 hw5-clubs:local
~~~

~~~console
$ docker ps --filter name=hw5-clubs
CONTAINER ID   IMAGE             COMMAND                  CREATED        STATUS                  PORTS                      NAMES
a5c38a5f67d9   hw5-clubs:local   "python server.py --…"   1 second ago   Up Less than a second   127.0.0.1:8000->8000/tcp   hw5-clubs
~~~

~~~console
$ curl -siS http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' --data '{"jsonrpc":"2.0","method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"hw5","version":"1.0"}},"id":1}'
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 15:58:13 GMT
server: uvicorn
content-type: application/json
content-length: 275

{"jsonrpc":"2.0","id":1,"result":{"capabilities":{"prompts":{"listChanged":false},"resources":{"listChanged":false,"subscribe":false},"tools":{"listChanged":false}},"protocolVersion":"2025-11-25","serverInfo":{"name":"Клубное расписание","version":"0.1.0"}}}
~~~

~~~console
$ curl -siS http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"notifications/initialized","params":{}}'
HTTP/1.1 202 Accepted
date: Sun, 20 Dec 2026 15:58:13 GMT
server: uvicorn
content-type: application/json
content-length: 0
~~~

~~~console
$ curl -siS http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"tools/list","params":{},"id":2}'
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 15:58:13 GMT
server: uvicorn
content-type: application/json
content-length: 767

{"jsonrpc":"2.0","id":2,"result":{"tools":[{"description":"Проверить связь с сервером","inputSchema":{"properties":{},"type":"object","title":"pingArguments"},"name":"ping","outputSchema":{"properties":{"result":{"title":"Result","type":"string"}},"required":["result"],"type":"object","title":"pingOutput"}},{"description":"Найти аудиторию клуба по точному идентификатору","inputSchema":{"properties":{"club_id":{"title":"Club Id","type":"string"}},"required":["club_id"],"type":"object","title":"lookup_club_roomArguments"},"name":"lookup_club_room","outputSchema":{"properties":{"result":{"title":"Result","type":"string"}},"required":["result"],"type":"object","title":"lookup_club_roomOutput"}}]}}
~~~

~~~console
$ curl -siS http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"tools/call","params":{"name":"lookup_club_room","arguments":{"club_id":"orbit"}},"id":3}'
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 15:58:13 GMT
server: uvicorn
content-type: application/json
content-length: 135

{"jsonrpc":"2.0","id":3,"result":{"content":[{"text":"Б-204","type":"text"}],"isError":false,"structuredContent":{"result":"Б-204"}}}
~~~

~~~console
$ curl -siS http://127.0.0.1:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -H 'MCP-Protocol-Version: 2025-11-25' --data '{"jsonrpc":"2.0","method":"tools/call","params":{"name":"lookup_club_room","arguments":{"club_id":"ORBIT"}},"id":4}'
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 15:58:13 GMT
server: uvicorn
content-type: application/json
content-length: 175

{"jsonrpc":"2.0","id":4,"result":{"content":[{"text":"Клуб не найден","type":"text"}],"isError":false,"structuredContent":{"result":"Клуб не найден"}}}
~~~

## на 10 — вопрос ассистенту

для этого написал небольшой клиент, назвал его clubchat. модель взял локальную — `mistral:latest` через ollama. контейнер с прошлого пункта оставил запущенным, так что клиент подключается к нему напрямую по `http://127.0.0.1:8000/mcp`

я спросил только где встречается клуб. клиент передал модели вопрос и список инструментов из `tools/list`, а она сама выбрала `lookup_club_room` и подставила `orbit`. дальше клиент вызвал инструмент и передал результат обратно модели

~~~console
$ .venv/bin/python client.py
Пользователь: Где встречается клуб с идентификатором orbit?
tools/call: {"name": "lookup_club_room", "arguments": {"club_id": "orbit"}}
Результат: {"content": [{"text": "Б-204", "type": "text"}], "isError": false, "structuredContent": {"result": "Б-204"}}
Ассистент:  Б-204
~~~

потом остановил контейнер через `docker stop hw5-clubs`
