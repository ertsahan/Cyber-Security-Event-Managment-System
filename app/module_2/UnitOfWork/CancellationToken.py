import asyncio # Asenkron (Paralel) Programlamada kullanılır.
from typing import final

@final
class CancellationToken:
    def __init__(self) -> None:
        self.is_cancelled = False

    def cancel(self) -> None:
        self.is_cancelled = True

    def raise_if_cancelled(self) -> None:
        if self.is_cancelled:
            raise asyncio.CancelledError("Bu işlem durduruldu - (İptal Edildi).")
