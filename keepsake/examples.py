"""Fictional demo, run only in a temporary collection."""
import time
from datetime import date

from collection import SOURCES, database, refresh

EXAMPLES = [
    ("12-14", "Above the Clouds", "The trail disappeared into fog halfway up Mount Si. You kept climbing, and at the top you ate a squashed sandwich in brilliant sunshine.", "Adventure", "summit"),
    ("11-22", "Side B, At Last", "You finished the song that sat on your hard drive for two years. The last sound on the track is the click of your kitchen light.", "Creativity", "record"),
    ("11-03", "A Little More Wild", "The first bee found your balcony garden today. Six weeks ago there was only a crate and a packet of seeds.", "Growth", "sprout"),
    ("10-18", "Off the Map", "You took the ferry alone with no plan for the other side. You came home with a sketchbook full of boats.", "Adventure", "boat"),
    ("09-16", "The Sunday Table", "After months in a new city, you invited the neighbors for coffee. Someone brought chairs, someone brought cake, and nobody left until dark.", "Connection", "cup"),
    ("08-04", "Hello, Outside World", "You published your neighborhood repair map. A stranger used it to find a shop that could save their old radio.", "Building", "rocket"),
    ("07-20", "In a Different Light", "You picked one frame from each of your evening walks and hung your first photo series at the library.", "Creativity", "camera"),
    ("06-12", "Margins Full of Ink", "You reached the last page of your first novel in Spanish. You went back and read the opening chapter without the dictionary.", "Learning", "book"),
    ("04-01", "Goodnight, City", "You woke up before sunrise to watch the last stars fade in the desert with your sister.", "Wonder", "moon"),
    ("02-09", "A Way Back", "After getting lost on your first outing, you returned and led the whole group home by compass.", "Adventure", "compass"),
    ("01-08", "The Quiet Fix", "Your first contribution to a screen reader project shipped. The menu finally reads each item once.", "Building", "code"),
    ("12-21", "Stitched Together", "You repaired your grandfather’s red scarf and wore it on the winter solstice walk.", "Family", "heart"),
]


def populate():
    today = date.today()
    year = today.year - (today.strftime("%m-%d") < "12-14")
    with database() as db:
        db.execute("UPDATE preferences SET welcomed=1")
        for i, (day, title, story, theme, motif) in enumerate(EXAMPLES):
            db.execute("""INSERT INTO moments(day,title,story,theme,motif,source,due,favorite)
                       VALUES (?,?,?,?,?,?,0,?)""",
                       (f"{year - (i == 11)}-{day}", title, story, theme, motif, SOURCES[i % 3], int(i in (1, 4, 7))))
        db.execute("UPDATE moments SET series='Finding my way outdoors' WHERE motif IN ('summit','compass')")
        db.executemany("INSERT INTO goals(source,title,condition,hidden,updated) VALUES ('conversation',?,?,?,0)", [
            ("The Listening Room", "Play your original song at the neighborhood open mic.", 0),
            ("An Extra Chair", "Host a neighborhood supper at the community garden.", 1),
        ])
        refresh(db, time.time())
        db.execute("UPDATE moments SET notified=2 WHERE motif NOT IN ('record','summit')")
        db.execute("UPDATE replays SET notified=2 WHERE period!=(SELECT max(period) FROM replays)")
