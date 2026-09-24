import json, requests, time

AGENT_CARD_URL = "http://localhost:8080/.well-known/agent.json"

def rpc_call(endpoint, method, params, id_="1"):
    body = {"jsonrpc":"2.0","method":method,"params":params,"id":id_}
    r = requests.post(endpoint, json=body, timeout=10)
    r.raise_for_status()
    data = r.json()
    if "error" in data:
        raise RuntimeError(data["error"])
    return data["result"]

def main():
    # 1) Discover Agent B via its Agent Card
    card = requests.get(AGENT_CARD_URL, timeout=5).json()
    print("Discovered agent:", card["name"], "capabilities:", [c["kind"] for c in card["capabilities"]])
    endpoint = card["endpoint"]

    # 2) Submit a task
    print("Submitting sum_numbers task (2 + 3)…")
    result = rpc_call(endpoint, "submitTask", {"kind": "sum_numbers", "input": {"a": 2, "b": 3}}, id_="101")
    task_id = result["taskId"]
    print("Got taskId:", task_id)

    # 3) Poll until completion
    while True:
        task = rpc_call(endpoint, "getTask", {"taskId": task_id}, id_="102")
        print("Status:", task["status"])
        if task["status"] in ["completed", "failed"]:
            print("Final:", json.dumps(task, indent=2))
            break
        time.sleep(0.5)

if __name__ == "__main__":
    # pip install requests
    main()
