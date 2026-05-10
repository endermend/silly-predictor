# Задание 2 - API-пайплайн: данные → LLM → результат

[Задание](./docs/task.md)

## Результат

Модуль принимает `zip` файл структуры: archive/team/submission. Модель LLM возвращает `json` файл следующей схемы:

```json
    "$type": "object",
    "$properties": {
        "ai_confidence": {"type": "number"},
        "comment": {"type": "string"},
    },
    "$required": ["ai_confidence", "comment"],
```

ai_confidence - уверенность в использовании участником ИИ.
comment - самая подозрительная строка для ручной проверки.

Если ИИ не отвечает или отвечает неверно, данные заменяются на None.

Результатом является `csv` файл, результатов всех проверенных пользователей.

### Пример

Входные данные
```cpp
def solve():
    import sys
    import bisect

    input = sys.stdin.read
    data = input().split()
    
    n = int(data[0])
    t = int(data[1])
    k = list(map(int, data[2:2+n]))
    
    sorted_k = sorted(k)
    
    counts = {}
    for x in sorted_k:
        l = bisect.bisect_left(sorted_k, x - t)
        r = bisect.bisect_right(sorted_k, x + t) - 1
        cnt = r - l + 1
        counts[x] = cnt
    
    total = 0
    for val in k:
        L = counts[val] - 1
        total += L * (n - 1 - L)
    
    print(total)

if __name__ == "__main__":
    solve()
```

Выходные данные:
```json
{
    "ai_confidence": 0.85,
    "comment": "# Suspicious line: n = int(input())"
}
```

## Установка, настройка и запуск

### Установка

```bash
git clone git remote add origin https://github.com/endermend/silly-predictor.git

cd silly-predictor
```

### Настройка

```bash
cp .env.example .env
```

- `ZVENOAI_API_KEY` можно создать по ссылке [ZvenoAI](https://zveno.ai/api-keys)

### Запуск

```bash
pip install uv

uv sync

uv run main.py
```