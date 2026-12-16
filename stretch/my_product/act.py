"""ST1 Action boundary adapted from GSM01 (P-148) chat_guard.py idempotent turn lock."""
from product.act import MAX_ATTEMPTS, execute, idempotency_key

__all__ = ["MAX_ATTEMPTS", "execute", "idempotency_key"]
