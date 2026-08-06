"""Consistent JSON envelopes so every endpoint fails the same shape of
error, satisfying the 400/404/500 structured-error requirement."""

from flask import jsonify


def success(data, status=200):
    return jsonify(data), status


def error(message, status=400, code=None):
    return jsonify({"error": message, "code": code or status}), status
