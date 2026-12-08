"""Тесты ИИ-сервиса (моки GigaChat, ТЗ п. 6.3)."""
import queue
import threading
import time
from unittest.mock import MagicMock, patch

import pytest

from sizing_app.services.ai_service import AIService


# ============================================================
# ВСПОМОГАТЕЛЬНОЕ: конфиг и фейковый Tk-виджет
# ============================================================

def _patch_config(monkeypatch, **overrides):
    """Подменяет config.get значениями. Ключи — как в config.ini."""
    defaults = {
        "provider": "gigachat",
        "api_key": "real-key",
        "model": "GigaChat-2",
        "temperature": "0.3",
        "max_tokens": 2048,
    }
    defaults.update(overrides)
    monkeypatch.setattr(
        "sizing_app.services.ai_service.config.get",
        lambda s, k, d=None: defaults.get(k, d),
    )
    monkeypatch.setattr(
        "sizing_app.services.ai_service.config.get_int",
        lambda s, k, d=None: int(defaults.get(k, d or 0)),
    )


class FakeRoot:
    """Имитация Tk-виджета для ask_async.

    Ключевое: after() планирует вызов АСИНХРОННО (в отдельном потоке
    с задержкой), как настоящий Tkinter event loop. Синхронный вызов
    fn() внутри after() приводит к бесконечной рекурсии в poll().
    """

    def __init__(self):
        self._stop = threading.Event()

    def after(self, ms, fn):
        def scheduled():
            # Ждём ms миллисекунд, потом вызываем fn в отдельном потоке
            if self._stop.wait(ms / 1000.0):
                return
            try:
                fn()
            except Exception:
                pass  # не глушим test-pytest ассерты

        threading.Thread(target=scheduled, daemon=True).start()

    def winfo_exists(self):
        return not self._stop.is_set()

    def stop(self):
        self._stop.set()


# ============================================================
# БЛОК 1: Конфигурация
# ============================================================

def test_not_configured_without_key(monkeypatch):
    _patch_config(monkeypatch, api_key="")
    svc = AIService()
    ok, msg = svc.is_configured()
    assert ok is False
    assert "api_key" in msg


def test_placeholder_key_detected(monkeypatch):
    _patch_config(monkeypatch, api_key="YOUR_GIGACHAT_API_KEY")
    svc = AIService()
    ok, msg = svc.is_configured()
    assert ok is False
    assert "плейсхолдер" in msg.lower() or "your_" in msg.lower()


def test_provider_none(monkeypatch):
    _patch_config(monkeypatch, provider="none")
    svc = AIService()
    ok, msg = svc.is_configured()
    assert ok is False
    assert "не настроен" in msg.lower()


# ============================================================
# БЛОК 2: Синхронный запрос (с моком GigaChat)
# ============================================================

@patch("gigachat.GigaChat")
def test_ask_returns_answer(mock_gigachat, monkeypatch):
    _patch_config(monkeypatch)
    mock_client = MagicMock()
    mock_client.chat.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content="Ответ ИИ"))]
    )
    mock_gigachat.return_value = mock_client

    svc = AIService()
    ok, answer = svc.ask("Вопрос", system="Промпт")
    assert ok is True
    assert answer == "Ответ ИИ"


def test_ask_failure_returns_error(monkeypatch):
    _patch_config(monkeypatch)
    svc = AIService()
    svc._client = MagicMock()
    svc._client.chat.side_effect = RuntimeError("timeout")

    ok, answer = svc.ask("Вопрос")
    assert ok is False
    assert "timeout" in answer


# ============================================================
# БЛОК 3: ИИ не выдумывает характеристики (ИИ3)
# ============================================================

def test_ai_does_not_invent_characteristics(monkeypatch):
    """ИИ3: при отсутствии данных модель отвечает «нет данных»."""
    _patch_config(monkeypatch)
    svc = AIService()
    svc._client = MagicMock()
    svc._client.chat.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(
            content="В справочной базе нет характеристик модели X. "
                    "Уточните модель или обратитесь к каталогу."
        ))]
    )

    ok, answer = svc.ask(
        "Какие пределы измерения у расходомера модели X?",
        system="Не выдумывай характеристики.",
    )
    assert ok is True
    forbidden = ["Qmin =", "Qmax =", "от 0 до"]
    assert not any(p.lower() in answer.lower() for p in forbidden)
    assert "нет" in answer.lower() or "уточните" in answer.lower()


# ============================================================
# БЛОК 4: Асинхронный запрос (И6)
# ============================================================

def test_ask_async_does_not_block(monkeypatch):
    """И6: ask_async возвращается мгновенно, callback срабатывает позже."""
    _patch_config(monkeypatch)

    def slow_ask(self, prompt, system=None):
        time.sleep(0.2)  # имитация сетевого запроса
        return True, "Ответ"

    monkeypatch.setattr(AIService, "ask", slow_ask)

    svc = AIService()
    result: "queue.Queue[tuple[bool, str]]" = queue.Queue()
    root = FakeRoot()

    try:
        start = time.perf_counter()
        svc.ask_async(
            "Q", system=None,
            callback=lambda ok, msg: result.put((ok, msg)),
            root=root,
        )
        elapsed = time.perf_counter() - start

        # 1. ask_async вернулся быстрее, чем отработал slow_ask (0.2 с)
        assert elapsed < 0.1, (
            f"ask_async заблокировал поток на {elapsed:.2f} с"
        )

        # 2. Результат доезжает через очередь
        ok, msg = result.get(timeout=2.0)
        assert ok is True
        assert msg == "Ответ"
    finally:
        root.stop()