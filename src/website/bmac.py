import hashlib
import hmac
import json
import logging
import os
import threading

from flask import Blueprint, Response, request

from core.globals import DATA_DIR

log = logging.getLogger(__name__)

bp = Blueprint("bmac", __name__)

SUPPORTERS_FILE = DATA_DIR / "supporters.json"
PAYMENTS_FILE = DATA_DIR / "bmac_payments.json"

CURRENCY = "GBP"
ANONYMOUS = "Someone"

_lock = threading.Lock()


class BrokenFile(Exception):
    pass


def _load(path, default):
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return default
    try:
        return json.loads(text)
    except ValueError:
        raise BrokenFile(path.name) from None


def _save(path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    text = json.dumps(data, indent=4, ensure_ascii=False) + "\n"
    temp.write_text(text, encoding="utf-8")
    temp.replace(path)


def _valid_signature(body: bytes, signature: str) -> bool:
    secret = os.environ.get("BMAC_SECRET", "")
    if not secret or not signature:
        return False
    expected = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


def _display_name(data: dict) -> str:
    name = str(data.get("supporter_name") or "").strip()
    if not name or data.get("supporter_name_type", "default") != "default":
        return ANONYMOUS
    return name


def _add(supporters: list, name: str, amount: float) -> None:
    for entry in supporters:
        if str(entry.get("name", "")).casefold() == name.casefold():
            entry["amount"] = round(float(entry.get("amount", 0)) + amount, 2)
            break
    else:
        supporters.append({"name": name, "amount": round(amount, 2)})
    supporters[:] = [entry for entry in supporters if float(entry.get("amount", 0)) > 0]


def _apply(kind: str, data: dict) -> None:
    payment = str(data.get("id", ""))
    if not payment:
        log.warning("BMAC %s without a payment id, ignored", kind)
        return
    if str(data.get("currency", "")).upper() != CURRENCY:
        log.warning(
            "BMAC payment %s is in %s, not counted", payment, data.get("currency")
        )
        return

    with _lock:
        payments = _load(PAYMENTS_FILE, {})
        supporters = _load(SUPPORTERS_FILE, [])

        if kind == "donation.created":
            if payment in payments:
                return
            entry = {
                "name": _display_name(data),
                "amount": float(data.get("amount", 0)),
            }
            payments[payment] = entry
            _add(supporters, entry["name"], entry["amount"])
        else:
            entry = payments.get(payment)
            if entry is None or entry.get("refunded"):
                return
            entry["refunded"] = True
            _add(supporters, entry["name"], -entry["amount"])

        _save(SUPPORTERS_FILE, supporters)
        _save(PAYMENTS_FILE, payments)


@bp.post("/webhooks/bmac")
def webhook() -> Response:
    body = request.get_data()
    if not _valid_signature(body, request.headers.get("x-signature-sha256", "")):
        return Response(status=401)

    try:
        event = json.loads(body)
        kind = event["type"]
        data = event.get("data") or {}
    except ValueError, KeyError, TypeError, AttributeError:
        return Response(status=400)
    if not isinstance(data, dict):
        return Response(status=400)

    counted = kind in ("donation.created", "donation.refunded")
    if event.get("live_mode") is True and counted:
        try:
            _apply(kind, data)
        except BrokenFile as error:
            log.error("BMAC webhook skipped, %s isn't valid JSON", error)
            return Response(status=503)

    return Response(status=200)
