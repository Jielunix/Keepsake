"""Three fictional observation experiments, with no collection or live history."""
import sys

from .observations import JOURNAL, trial

DIFFICULT = (
    JOURNAL[0],
    ("2026-07-02", "I nearly finished my exhibition portfolio."),
    ("2026-07-04", "I never finished the portfolio for the first show."),
    JOURNAL[2],
    ("2026-07-08", "The exhibition was cancelled before my print went on display."),
    ("2026-07-10", "My friend showed her first print at a gallery."),
    ("2026-07-26", "A different gallery opened today with my print on public display for the first time."),
)
RETELLINGS = (
    ("2026-07-18", "Our family trip to Hobart was the highlight of my year."),
    ("2026-07-19", "Our family trip to Hobart was the highlight of my year."),
    ("2026-08-06", "That July holiday in Hobart with my family was the best part of my year."),
    ("2026-10-11", "I went back to Hobart in October for a separate trip, a wonderful solo holiday."),
)


def batches():
    journal = list(JOURNAL)
    for month, (subject, city, change) in enumerate((
        ("pottery", "Perth", "I started a new job."),
        ("drawing", "Darwin", "I moved in with my partner."),
        ("weaving", "Adelaide", "I switched to part-time work."),
        ("painting", "Sydney", "I became a carer for my dad."),
        ("dance", "Melbourne", "I went back to university."),
        ("woodworking", "Brisbane", "I moved to the countryside."),
        ("singing", "Cairns", "I became a parent."),
        ("sculpture", "Canberra", "I started working for myself."),
        ("printmaking", "Geelong", "I graduated and left campus."),
    ), start=1):
        for day, text in enumerate((
            f"I'd love to learn {subject}.",
            f"When does the {subject} studio open?",
            f"I completed my first {subject} course.",
            f"I'll always remember watching the sunrise with my sister in {city}.",
            change,
            f"The bus to {city} leaves at noon.",
        ), start=1):
            journal.append((f"2027-{month:02}-{day:02}", text))
    return (journal[:6], journal[:30], journal)


def run(name, url):
    cases = [("Difficult evidence", DIFFICULT), ("Retellings", RETELLINGS)]
    cases.extend(("Batch size", batch) for batch in batches())
    for label, journal in cases:
        print(f"\n{label} · {len(journal)} records", flush=True)
        result = trial(name, url, journal)
        kept = result["observations"]
        tokens = result["tokens"]
        usage = f"{tokens} tokens ({tokens / len(journal):.1f} per record)" if tokens else "tokens unavailable"
        seconds = result["seconds"]
        print(f"{len(kept)} observations · {usage} · {seconds} s ({seconds / len(journal):.3f} s per record) · {result['verification']}")
        if label == "Batch size":
            continue
        linked = {r["record"]: o["record"] for o in kept for r in o.get("retellings", [])}
        for i, (_, text) in enumerate(journal):
            if i in linked:
                print(f"  {i}. {text}  [retelling of {linked[i]}]")
                continue
            matches = [o for o in kept if o["record"] == i]
            print(f"  {i}. {text}" + ("" if matches else "  [skipped]"))
            for item in matches:
                print(f"     {', '.join(item['purposes'])} → {item['quote']}")
        if label == "Retellings":
            july = sum(o["record"] < 3 for o in kept)
            print(f"  July trip: {july} observations, October trip: {len(kept) - july} (expect one each)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 -m keepsake.experiments MODEL ENDPOINT (five requests, may incur charges)")
    try:
        run(*sys.argv[1:])
    except ValueError as error:
        sys.exit(str(error))
