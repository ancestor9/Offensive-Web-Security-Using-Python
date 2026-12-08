#!/usr/bin/env python3
import subprocess
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

app = FastAPI()
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def index_get(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "result": None})


@app.post("/", response_class=HTMLResponse)
async def index_post(request: Request, user_input: str = Form(...)):
    cmd = f'echo $({user_input})'

    if 'flag' in cmd:
        return templates.TemplateResponse(
            "index.html", {"request": request, "result": "No!"}
        )

    try:
        output = subprocess.check_output(['/bin/sh', '-c', cmd], timeout=5)
        result = output.decode('utf-8')
    except subprocess.TimeoutExpired:
        result = "Timeout"
    except subprocess.CalledProcessError:
        result = "Error"

    return templates.TemplateResponse("index.html", {"request": request, "result": result})


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)