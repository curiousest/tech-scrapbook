from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import uvicorn, uuid, time
from typing import Dict, Any

app = FastAPI()
# In-memory task table: { task_id: {status, kind, input, result, updated_at} }
TASKS: Dict[str, Dict[str, Any]] = {}

def jsonrpc_result(id_, result):
    return {"jsonrpc": "2.0", "id": id_, "result": result}

def jsonrpc_error(id_, code, message):
    return {"jsonrpc": "2.0", "id": id_, "error": {"code": code, "message": message}}

@app.post("/rpc")
async def rpc(request: Request):
    payload = await request.json()
    method = payload.get("method")
    params = payload.get("params", {}) or {}
    id_ = payload.get("id")

    try:
        if method == "submitTask":
            kind = params.get("kind")
            task_input = params.get("input", {})
            if kind != "sum_numbers":
                return JSONResponse(jsonrpc_error(id_, -32602, "Unsupported kind"), status_code=400)

            # Create a task entry
            task_id = str(uuid.uuid4())
            TASKS[task_id] = {
                "status": "working",
                "kind": kind,
                "input": task_input,
                "result": None,
                "updated_at": time.time(),
            }

            # Do the tiny “work”
            try:
                a = float(task_input["a"])
                b = float(task_input["b"])
                result = a + b
                TASKS[task_id]["result"] = {"sum": result}
                TASKS[task_id]["status"] = "completed"
                TASKS[task_id]["updated_at"] = time.time()
            except Exception as e:
                TASKS[task_id]["status"] = "failed"
                TASKS[task_id]["result"] = {"error": str(e)}
                TASKS[task_id]["updated_at"] = time.time()

            return JSONResponse(jsonrpc_result(id_, {"taskId": task_id}))

        elif method == "getTask":
            task_id = params.get("taskId")
            if not task_id or task_id not in TASKS:
                return JSONResponse(jsonrpc_error(id_, -32000, "Unknown taskId"), status_code=404)
            return JSONResponse(jsonrpc_result(id_, TASKS[task_id]))

        else:
            return JSONResponse(jsonrpc_error(id_, -32601, "Method not found"), status_code=404)

    except Exception as e:
        return JSONResponse(jsonrpc_error(id_, -32603, f"Internal error: {e}"), status_code=500)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8080)
