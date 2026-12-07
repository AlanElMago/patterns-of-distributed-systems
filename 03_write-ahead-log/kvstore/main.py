import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from http import HTTPStatus
from json import JSONDecodeError
from typing import TypedDict, cast

import config
import uvicorn
from kvstore import KVStore
from starlette.applications import Starlette
from starlette.endpoints import HTTPEndpoint
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route
from starlette.types import ExceptionHandler

log = logging.getLogger('uvicorn.app')




async def handle_error(_: Request, e: Exception) -> JSONResponse:
    e = cast(HTTPException, e)  # only registered for HTTPException

    return JSONResponse({'detail': e.detail}, status_code=e.status_code)

exception_handlers: dict[type[Exception], ExceptionHandler] = {
    HTTPException: handle_error
}




class AppState(TypedDict):
    kvstore: KVStore[str, int]

@asynccontextmanager
async def lifespan(_: Starlette) -> AsyncGenerator[AppState]:
    yield {'kvstore': KVStore[str, int].build()}




class RootEndpoint(HTTPEndpoint):
    def get(self, req: Request[AppState]) -> JSONResponse:
        kvstore = req.state['kvstore']
        key     = req.path_params.get('key')

        if key is None:
            status_code = HTTPStatus.BAD_REQUEST
            detail = 'request path must be of the form "/{key}"'
            raise HTTPException(status_code, detail)

        value = kvstore.get(key)

        if value is None:
            status_code = HTTPStatus.NOT_FOUND
            detail = f'key "{key}" not found in the key-value store'
            raise HTTPException(status_code, detail)

        address = f'{req.client.host}:{req.client.port}' if req.client else '-'
        log.info(f'{address} GET /{key} -> {value}')

        content     = {'value': value}
        status_code = HTTPStatus.OK

        return JSONResponse(content, status_code)

    async def put(self, req: Request[AppState]) -> JSONResponse:
        try:
            data  = cast(dict[str, int], await req.json())
            value = data.get('value')
        except (AttributeError, TypeError, JSONDecodeError):
            status_code = HTTPStatus.BAD_REQUEST
            detail = 'request body must be a JSON object with a "value" field of type int'
            raise HTTPException(status_code, detail)

        if not isinstance(value, int):
            status_code = HTTPStatus.BAD_REQUEST
            detail = 'request body must be a JSON object with a "value" field of type int'
            raise HTTPException(status_code, detail)

        kvstore = req.state['kvstore']
        key = req.path_params.get('key')

        if key is None:
            status_code = HTTPStatus.BAD_REQUEST
            detail = 'request path must be of the form "/{key}"'
            raise HTTPException(status_code, detail)

        curr_value = kvstore.get(key)
        next_value = value

        address = f'{req.client.host}:{req.client.port}' if req.client else '-'
        log.info(f'{address} PUT /{key} -> {next_value}')

        kvstore.put(key, next_value)

        content = {'value': next_value}
        status_code = HTTPStatus.CREATED \
                if curr_value is None else HTTPStatus.OK

        return JSONResponse(content, status_code)

class AddEndpoint(HTTPEndpoint):
    async def put(self, req: Request[AppState]) -> JSONResponse:
        try:
            data  = cast(dict[str, int], await req.json())
            value = data.get('value')
        except (AttributeError, TypeError, JSONDecodeError):
            status_code = HTTPStatus.BAD_REQUEST
            detail = 'request body must be a JSON object with a "value" field of type int'
            raise HTTPException(status_code, detail)

        if not isinstance(value, int):
            status_code = HTTPStatus.BAD_REQUEST
            detail = 'request body must be a JSON object with a "value" field of type int'
            raise HTTPException(status_code, detail)

        kvstore = req.state['kvstore']
        key     = req.path_params.get('key')

        if key is None:
            status_code = HTTPStatus.BAD_REQUEST
            detail = 'request path must be of the form "/add/{key}"'
            raise HTTPException(status_code, detail)

        curr_value = kvstore.get(key)
        next_value = value if curr_value is None else curr_value + value

        address = f'{req.client.host}:{req.client.port}' if req.client else '-'
        log.info(f'{address} PUT /{key} (+{value}) -> {next_value}')

        kvstore.put(key, next_value)

        content = {'value': next_value}
        status_code = HTTPStatus.CREATED \
                if curr_value is None else HTTPStatus.OK

        return JSONResponse(content, status_code)

routes = [
    Route('/{key}', RootEndpoint),
    Route('/add/{key}', AddEndpoint)
]




app = Starlette(
    routes=routes,
    exception_handlers=exception_handlers,
    lifespan=lifespan
)

def main() -> None:
    server = uvicorn.Server(uvicorn.Config(
        app  = app,
        host = '0.0.0.0',
        port = 42000,
        log_config = config.LOGGING
    ))

    server.run()

if __name__ == '__main__':
    main()
