#!/usr/bin/env python3
"""Make Siftglass's sample data: made-up, seeded, the same bytes every run.

    python3 tools/siftglass_data.py              # siftglass/data/*
    python3 tools/siftglass_data.py --big 200000 # also siftglass/user/trips-big.csv, for timing

Every dataset is invented (no real places or people), so it can ship under the
repository's licence. Each one has a few things worth finding with filters and
charts: seasons, a rainy town, a wet week, a variety that bears more, a fare rise.
"""
import json, math, os, random, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "siftglass", "data")


def weather(rnd):
    towns = {  # name: (mean temp, swing, rain chance, wind)
        "Harrowmere": (11.0, 9.0, 0.45, 18),
        "Saltreach": (14.5, 6.0, 0.30, 26),
        "Upper Fell": (6.5, 11.0, 0.55, 22),
    }
    skies = ["clear", "cloud", "rain", "fog", "snow"]
    rows = ["date,town,temp_c,low_c,rain_mm,wind_kmh,sky"]
    start = datetime.date(2024, 1, 1)
    for d in range(731):
        day = start + datetime.timedelta(days=d)
        season = -math.cos((d % 365.25) / 365.25 * 2 * math.pi)
        wet_week = 280 <= d < 287  # a storm week in October 2024
        for town, (mean, swing, rain_p, wind) in towns.items():
            t = mean + swing * season + rnd.gauss(0, 2.2)
            low = t - abs(rnd.gauss(6, 2))
            raining = rnd.random() < (0.95 if wet_week else rain_p)
            rain = round(rnd.expovariate(1 / (18 if wet_week else 4.5)), 1) if raining else 0
            w = max(0, round(rnd.gauss(wind + (25 if wet_week else 0), 7)))
            if raining and t < 1:
                sky = "snow"
            elif raining:
                sky = "rain"
            else:
                sky = rnd.choices(["clear", "cloud", "fog"], [5, 4, 1])[0]
            # A broken gauge: Saltreach has no rain readings for nine days in March 2025.
            rain_s = "" if (town == "Saltreach" and 435 <= d < 444) else f"{rain:g}"
            rows.append(f"{day.isoformat()},{town},{t:.1f},{low:.1f},{rain_s},{w},{sky}")
    return "\n".join(rows) + "\n"


def orchard(rnd):
    varieties = {"Russet Lantern": 31, "Ember Pip": 24, "Greycoat": 19, "Maidenblush": 27, "Winter Bell": 22}
    grades = ["A", "A", "A", "B", "B", "C"]
    out = []
    tree = 0
    for row in range(1, 9):
        for _ in range(20):
            tree += 1
            var = rnd.choice(list(varieties))
            age = rnd.randint(3, 40)
            for year in (2023, 2024, 2025):
                base = varieties[var] * min(1.0, (age + year - 2023) / 12)
                kg = round(max(0, rnd.gauss(base, base * 0.2)) * (0.6 if year == 2024 and row in (7, 8) else 1), 1)
                picked = datetime.date(year, 9, 1) + datetime.timedelta(days=rnd.randint(0, 45))
                rec = {"tree": f"T{tree:03d}", "variety": var, "row": row, "year": year, "age": age + year - 2023,
                       "kg": kg, "picked": picked.isoformat(), "grade": rnd.choice(grades), "organic": row <= 3}
                if rnd.random() < 0.03:
                    rec["note"] = rnd.choice(["frost damage", "wasps", "new graft", "storm broke a limb"])
                out.append(rec)
    return out


def ferries(rnd):
    routes = [("Saltreach", "Gull Isle", 25), ("Saltreach", "Kestrel Point", 50), ("Gull Isle", "Kestrel Point", 35),
              ("Harrowmere", "Saltreach", 70)]
    out = []
    for frm, to, mins in routes:
        for dep in range(6, 22, 2 if mins < 60 else 4):
            for days in ("weekdays", "weekends"):
                if days == "weekends" and dep < 8:
                    continue
                out.append({"route": f"{frm} - {to}", "from": frm, "to": to, "departs": f"{dep:02d}:{rnd.choice(['00', '15', '30', '45'])}",
                            "days": days, "minutes": mins + rnd.randint(-3, 5), "fare": round(2.5 + mins * 0.09, 2),
                            "seats": rnd.choice([40, 60, 60, 120]), "cars": mins >= 50})
    return out


def trips(rnd, n):
    stops = ["Old Quay", "Mill Lane", "Market Cross", "Station", "Fell Road", "Hospital", "College", "Lighthouse",
             "North Gate", "Bridgefoot"]
    rows = ["trip,date,hour,from,to,km,minutes,fare,paid_by,rating"]
    start = datetime.date(2025, 1, 1)
    for i in range(n):
        day = start + datetime.timedelta(days=rnd.randrange(365))
        hour = min(23, max(0, int(rnd.choice([rnd.gauss(8.5, 1.5), rnd.gauss(17.5, 1.8), rnd.uniform(6, 24)]))))
        a, b = rnd.sample(stops, 2)
        km = round(rnd.lognormvariate(1.2, 0.55), 2)
        mins = max(2, round(km * rnd.uniform(2.2, 3.6) + (6 if hour in (8, 17, 18) else 0)))
        fare = round(2.0 + km * (1.1 if day < datetime.date(2025, 7, 1) else 1.35), 2)  # fares rose in July
        paid = rnd.choices(["card", "phone", "cash", "pass"], [5, 4, 1, 2])[0]
        rating = "" if rnd.random() < 0.3 else str(rnd.choices([1, 2, 3, 4, 5], [1, 1, 3, 8, 9])[0])
        rows.append(f"{i + 1},{day.isoformat()},{hour},{a},{b},{km},{mins},{fare},{paid},{rating}")
    return "\n".join(rows) + "\n"


def main():
    rnd = random.Random(20261203)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "weather.csv"), "w") as f:
        f.write(weather(rnd))
    with open(os.path.join(OUT, "orchard.json"), "w") as f:
        json.dump(orchard(rnd), f, indent=1)
        f.write("\n")
    with open(os.path.join(OUT, "ferries.yaml"), "w") as f:
        f.write("# The island ferries' timetable, by hand. One entry per sailing.\n")
        for r in ferries(rnd):
            first = True
            for k, v in r.items():
                v = json.dumps(v) if isinstance(v, str) else ("true" if v is True else "false" if v is False else v)
                f.write(("- " if first else "  ") + f"{k}: {v}\n")
                first = False
    with open(os.path.join(OUT, "trips.csv"), "w") as f:
        f.write(trips(rnd, 20000))
    if "--big" in sys.argv:
        n = int(sys.argv[sys.argv.index("--big") + 1])
        user = os.path.join(HERE, "..", "siftglass", "user")
        os.makedirs(user, exist_ok=True)
        with open(os.path.join(user, "trips-big.csv"), "w") as f:
            f.write(trips(random.Random(7), n))


if __name__ == "__main__":
    main()
