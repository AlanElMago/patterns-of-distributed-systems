import logging
from http import HTTPStatus
from typing import cast

from flask import Flask, Response, jsonify
from flask import request as req

from kvstore import KVStore

kv_store = KVStore[str, int].build()

app = Flask(__name__)
log = logging.getLogger('gunicorn.app')


@app.errorhandler(HTTPStatus.NOT_FOUND)
def not_found(_: Exception) -> tuple[Response, int]:
    return jsonify({'error': 'Not Found'}), HTTPStatus.NOT_FOUND


@app.errorhandler(HTTPStatus.METHOD_NOT_ALLOWED)
def method_not_allowed(_: Exception) -> tuple[Response, int]:
    return jsonify({'error': 'Method Not Allowed'}), \
           HTTPStatus.METHOD_NOT_ALLOWED


@app.route('/<key>', methods=['GET'])
def get(key: str) -> tuple[Response, int]:
    value = kv_store.get(key)

    if value is None:
        return jsonify({'error': 'Not Found'}), HTTPStatus.NOT_FOUND

    log.info(f'{req.remote_addr} GET /{key} -> {value}')

    return jsonify({'value': value}), HTTPStatus.OK


@app.route('/<key>', methods=['PUT'])
def put(key: str) -> tuple[Response, int]:
    data = cast(dict[str, int], req.get_json(silent=True))

    try:
        value = data.get('value')
    except AttributeError:
        return jsonify({'error': 'Bad Request'}), HTTPStatus.BAD_REQUEST

    if not isinstance(value, int):
        return jsonify({'error': 'Bad Request'}), HTTPStatus.BAD_REQUEST

    curr_value  = kv_store.get(key)
    status_code = HTTPStatus.CREATED if curr_value is None else HTTPStatus.OK
    next_value  = value if curr_value is None else curr_value

    log.info(f'{req.remote_addr} PUT /{key} -> {next_value}')

    kv_store.put(key, next_value)

    return jsonify({'value': next_value}), status_code


@app.route('/add/<key>', methods=['PUT'])
def add(key: str) -> tuple[Response, int]:
    data = cast(dict[str, int], req.get_json(silent=True))

    try:
        value = data.get('value')
    except AttributeError:
        return jsonify({'error': 'Bad Request'}), HTTPStatus.BAD_REQUEST

    if not isinstance(value, int):
        return jsonify({'error': 'Bad Request'}), HTTPStatus.BAD_REQUEST

    curr_value  = kv_store.get(key)
    status_code = HTTPStatus.CREATED if curr_value is None else HTTPStatus.OK
    next_value  = value if curr_value is None else curr_value + value

    log.info(f'{req.remote_addr} PUT /{key} (+{value}) -> {next_value}')

    kv_store.put(key, next_value)

    return jsonify({'value': value}), status_code
