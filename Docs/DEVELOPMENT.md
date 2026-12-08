# Brain Development

## Requirements

- Python 3.10+
- Python standard library only

## Run the tests

From the repository root:

```bash
python -m unittest discover -s tests -v
```

## Import check

```bash
python -c "from brain import BrainCore; print(BrainCore().think('Is this a question?'))"
```

## Development rules

- Keep the baseline deterministic and testable.
- Do not claim that heuristic classification is trained AI reasoning.
- Keep memory retention and persistence explicit.
- Avoid hardware access and network side effects in unit tests.
- Add tests for behavior before extending the core.
