'''
FastAPI와 MySQL을 활용하여 구현된 게시판 웹 서비스

1. 웹 브라우저와 웹 서버가 통신하는 프로토콜의 약자를 설명할 수 있다.
2. 웹 사이트 주소에 포함된 "https" 중 "s"가 어떤 의미를 나타내는지 설명할 수 있다.
3. 웹 브라우저와 서버가 이용자의 로그인 상태를 어떤 방법으로 유지하는지 설명할 수 있다.
4. 요청을 성공적으로 처리하였을 때, 웹 서버가 어떤 HTTP 상태 코드를 반환해야 하는지 설명할 수 있다.
5. 클라이언트의 요청에 오류가 있어서 요청을 처리하지 못했을 때, 웹 서버가 어떤 HTTP 상태 코드를 반환해야 하는지 설명할 수 있다.
6. 웹 서버 측에서 발생한 오류로 인해 요청을 처리하지 못했을 때, 웹 서버가 어떤 HTTP 상태 코드를 반환해야 하는지 설명할 수 있다.
7. 클라이언트와 서버 간의 데이터 전송 시, 인코딩과 암호화 간의 주요한 차이점을 설명할 수 있다.
8. 웹 애플리케이션에서 사용자의 입력을 검증하는 이유와 그 중요성을 설명할 수 있다.
9. HTTP 메소드에는 어떠한 종류가 있는지 나열할 수 있다.
10. GET 메소드와 POST 메소드의 차이가 무엇인지 설명할 수 있다.
11. 위의 웹 서비스에 어떤 엔드포인트들이 존재하는지 설명할 수 있다.
12. 각 엔드포인트가 수행하는 주요 기능에 대해 설명할 수 있다.
13. 각 기능을 수행하기 위해 사용되는 SQL 쿼리를 이해하고 설명할 수 있다.
14. 이용자가 POST /write_post 엔드포인트를 통해 게시글을 생성하는 경우, 브라우저, 웹 서비스, 그리고 데이터베이스 간의 상호작용 과정을 상세히 설명할 수 있다.

1번부터 10번까지의 질문은 웹 기초 지식에 관련된 내용이고, 11번부터 14번까지는 위 소스 코드와 관련된 질문입니다. 
만약 질문에 답을 할 수 없거나 질문이 이해가 안 된다면 강의를 수강하거나 실습 문제를 해결하는 데 어려움이 있을 수 있으므로, 
FastAPI 프레임워크와 데이터베이스를 사용한 간단한 웹 개발 공부를 먼저 선행해 보시기를 권장합니다.

'''
import os
import sqlite3
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from typing import Optional
from contextlib import asynccontextmanager

PAGINATION_SIZE = 10
DB_PATH = "board.db"

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield  # 여기서 앱이 실행됨
    # 종료 시 정리할 코드가 있다면 여기에

app = FastAPI(lifespan=lifespan)

templates = Jinja2Templates(directory="templates")


def connect_sqlite():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    return conn, cursor


def init_db():
    conn, cursor = connect_sqlite()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS posts (
            _id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL
        )
    ''')
    conn.commit()
    cursor.close()
    conn.close()

@app.get("/")
async def index():
    return RedirectResponse(url="/board")


@app.get("/board", response_class=HTMLResponse)
async def board(request: Request, page: Optional[str] = None):
    page_num = int(page) if page and page.isdigit() and int(page) > 0 else 1

    ret = []

    conn, cursor = connect_sqlite()
    try:
        query = 'SELECT _id, title FROM posts ORDER BY _id DESC LIMIT ? OFFSET ?'
        cursor.execute(query, (PAGINATION_SIZE, (page_num - 1) * PAGINATION_SIZE))
        ret = cursor.fetchall()
    except Exception as e:
        print(e, flush=True)
        raise HTTPException(status_code=400)
    finally:
        cursor.close()
        conn.close()

    return templates.TemplateResponse(
        "board.html", {"request": request, "page": page_num, "ret": ret}
    )


@app.get("/board/{post_id}", response_class=HTMLResponse)
async def board_post(request: Request, post_id: str):
    if not post_id or not post_id.isdigit() or int(post_id) < 1:
        raise HTTPException(status_code=400)

    ret = None

    conn, cursor = connect_sqlite()
    try:
        query = 'SELECT title, content FROM posts WHERE _id = ?'
        cursor.execute(query, (post_id,))
        ret = cursor.fetchone()
    except Exception as e:
        print(e, flush=True)
        raise HTTPException(status_code=400)
    finally:
        cursor.close()
        conn.close()

    if not ret:
        raise HTTPException(status_code=404)

    return templates.TemplateResponse(
        "post.html",
        {"request": request, "title": ret[0], "content": ret[1], "post_id": post_id},
    )


@app.get("/write_post", response_class=HTMLResponse)
async def write_post_form(request: Request):
    return templates.TemplateResponse("write_post.html", {"request": request})


@app.post("/write_post")
async def write_post(
    title: Optional[str] = Form(None), content: Optional[str] = Form(None)
):
    if title is None or content is None:
        raise HTTPException(status_code=400)

    conn, cursor = connect_sqlite()
    try:
        query = 'INSERT INTO posts (title, content) VALUES (?, ?)'
        cursor.execute(query, (title, content))
        conn.commit()
    except Exception as e:
        print(e, flush=True)
        raise HTTPException(status_code=400)
    finally:
        cursor.close()
        conn.close()

    return RedirectResponse(url="/board", status_code=303)


@app.post("/modify_post")
async def modify_post(
    request: Request,
    post_id: str = Form(...),
    title: Optional[str] = Form(None),
    content: Optional[str] = Form(None),
):
    if not post_id or not post_id.isdigit() or int(post_id) < 1:
        raise HTTPException(status_code=400)

    if title is None or content is None:
        conn, cursor = connect_sqlite()
        try:
            query = 'SELECT title, content FROM posts WHERE _id = ?'
            cursor.execute(query, (post_id,))
            ret = cursor.fetchone()
        except Exception as e:
            print(e, flush=True)
            raise HTTPException(status_code=400)
        finally:
            cursor.close()
            conn.close()

        if not ret:
            raise HTTPException(status_code=404)

        return templates.TemplateResponse(
            "modify_post.html",
            {"request": request, "title": ret[0], "content": ret[1], "post_id": post_id},
        )

    conn, cursor = connect_sqlite()
    try:
        query = 'UPDATE posts SET title=?, content=? WHERE _id = ?'
        cursor.execute(query, (title, content, post_id))
        conn.commit()
    except Exception as e:
        print(e, flush=True)
    finally:
        cursor.close()
        conn.close()

    return RedirectResponse(url=f"/board/{post_id}", status_code=303)


@app.post("/delete_post")
async def delete_post(post_id: str = Form(...), answer: Optional[str] = Form(None)):
    if not post_id or not post_id.isdigit() or int(post_id) < 1:
        raise HTTPException(status_code=400)

    if answer is None:
        return RedirectResponse(url=f"/board/{post_id}", status_code=303)

    if answer == 'y':
        conn, cursor = connect_sqlite()
        try:
            query = 'DELETE FROM posts WHERE _id = ?'
            cursor.execute(query, (post_id,))
            conn.commit()
        except Exception as e:
            print(e, flush=True)
        finally:
            cursor.close()
            conn.close()

        return RedirectResponse(url="/board", status_code=303)

    return RedirectResponse(url=f"/board/{post_id}", status_code=303)


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
    
    
'''
# 웹 보안(Web Security)이 주 목표라면: HTTP, FastAPI/DB 연동, 입력값 검증)에 집중하시면 되며, 
# 시스템 해킹이나 리버싱(악성코드 분석, 바이너리 분석)까지 폭넓게 익히고 싶다면: C 언어의 메모리 구조와 어셈블리 기초 필수 
'''
