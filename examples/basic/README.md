# Basic: check a supers schedule before animating

Demonstrates the reading-time check on two legal-style supers for a fictional subscription offer, using the BCAP hold rule at 25 fps.

```bash
python scripts/reading_time.py check examples/basic/supers.json
```

Expected result (exit code 1):

| id | words | available s | required s | result |
|---|---|---|---|---|
| offer | 6 | 3.1 | 3.2 | short by 0.1 s |
| terms | 10 | 2.8 | 5.0 | short by 2.2 s |

`offer` looks long enough on the timeline (3.6 s) but its entrance and exit take 0.5 s of that. Fix it by moving `out` to 4.7. `terms` cannot be fixed by nudging: cut words or give it 5.2 s.

Then split the line you intend to animate:

```bash
python scripts/split_text.py "Half price for your first month" --by word
```

Status: Tested with Python 3.13.14 on Windows 11.
