# Control Layer — Reference Implementation

Минимальный исполняемый контур слоя контроля для агентных платежей.

## Что есть

- `mandate.py` — мандат, версии, отзыв, pending
- `policy.py` — Local Policy Check
- `signals.py` — сигналы (динамика, новый контрагент) с конфигурируемыми порогами
- `gate.py` — Decision Gate (Auto-Execute / Observe / Escalate / Deny)
- `envelope.py` — конверт + хеш
- `channel_sim.py` — симулятор канала с проверкой отзыва
- `log.py` — append-only лог с цепочкой хешей
- `revocation.py` — видимый статус фиксации отзыва в трёх точках

## Как запустить

```bash
cd /workspace/artifacts/control_layer
python demo.py
```

Демо показывает четыре сценария от мандата до лога.

### Тесты

```bash
python test_core.py
python test_gate.py
python test_e2e.py
python test_log.py
python test_adversarial.py
python test_signals.py
python test_thresholds.py
python test_revocation.py
```

## Позиционирование

Это внешний слой контроля. Он не заменяет внутренний контроль банка (SAFR или аналог).  
Он фильтрует intent’ы до того, как они доходят до канала исполнения, и требует от канала последнюю проверку отзыва.

Подробности — в `agentic_payment_control_architecture.md`.
