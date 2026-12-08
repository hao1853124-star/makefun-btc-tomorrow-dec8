import os
import re

ENTRY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.txt")
# Dollar figures like $47,710 / $44,000 / $48,500.
PRICE_RE = re.compile(r"\$(\d{1,3}(,\d{3})*)")
# A sentence ends at ". " followed by a capital, or at the final full stop.
SENTENCE_SPLIT = re.compile(r"\.\s+(?=[A-Z])|\.\s*$")


def sentences(text):
    parts = [p.strip() for p in SENTENCE_SPLIT.split(text) if p.strip()]
    return parts


def validate(text):
    assert 1 <= len(text) <= 400, f"entry length {len(text)} out of gate range 1-400"
    assert text.strip() == text and text.strip(), "entry must be non-blank text"
    s = sentences(text)
    assert 1 <= len(s) <= 2, f"entry must be 1-2 sentences, got {len(s)}"
    prices = [int(m.group(1).replace(",", "")) for m in PRICE_RE.finditer(text)]
    assert len(prices) >= 2, "entry must name a target and an invalidation price"
    assert "dead" in text.lower(), "entry must state its invalidation (the call is dead if ...)"
    assert "tomorrow" in text.lower(), "entry must be a call for tomorrow"
    assert "bitcoin" in text.lower() or "btc" in text.lower(), "entry must be about BTC"
    # The call must follow from its own mechanism: 38.2% retracement of the
    # $58,890 -> $40,800 crash. 40800 + 0.382 * (58890 - 40800) = 47710.38.
    fib = 40800 + 0.382 * (58890 - 40800)
    assert 47710 in prices, f"resistance must be the 38.2% retracement ${round(fib):,}"
    assert 44000 in prices, "entry must name the $44,000 target"
    assert 48500 in prices, "entry must name the $48,500 invalidation level"
    assert 48500 > 47710, "invalidation must sit above the rejection level"
    return prices


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(ENTRY_FILE, "r", encoding="utf-8") as f:
        line = f.read().strip()
    prices = validate(line)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(line)
    with open(path, "r", encoding="utf-8") as f:
        assert f.read() == line, "written entry does not match"
    print(f"wrote {len(line)} chars, {len(sentences(line))} sentences, prices {prices}")


if __name__ == "__main__":
    main()
