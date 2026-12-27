import re
import unittest
from datetime import date, timedelta
from xml.etree import ElementTree as ET

from scripts.generate_farm import parse_calendar, render


def calendar(size=365):
    start = date(2026, 1, 1)
    return "".join(
        f'<td data-date="{start + timedelta(days=i)}" data-level="{i % 5}"></td>'
        for i in range(size)
    )


class FarmTests(unittest.TestCase):
    def test_calendar(self):
        self.assertEqual(len(parse_calendar(calendar(366))), 365)
        for bad in [
            calendar(364),
            calendar().replace("2026-02-01", "2025-02-01"),
            calendar().replace('level="4"', 'level="5"'),
            "",
        ]:
            with self.assertRaises(ValueError):
                parse_calendar(bad)

    def test_plants(self):
        days = parse_calendar(calendar())
        root = ET.fromstring(render(days))
        cells = root.findall(".//{*}g[@style]")
        cells = [g for g in cells if g.get("style").startswith("--lag:")]
        self.assertEqual(len(cells), 365)
        for cell, (day, level) in zip(cells, days.items()):
            self.assertEqual(cell.find("{*}title").text, f"{day} / {level}/4")
            plant = cell.find('./{*}g[@class="plant"]/{*}use')
            href = (
                plant.get("{http://www.w3.org/1999/xlink}href")
                if plant is not None
                else None
            )
            self.assertEqual(href, [None, "#seed", "#sprout", "#bush", "#fruit"][level])

    def test_counter(self):
        days = dict.fromkeys(parse_calendar(calendar()), 0)
        for day in list(days)[:3]:
            days[day] = 1
        css = render(days).split("@keyframes digit2{")[1].split("}}")[0]
        self.assertEqual(
            re.findall(r"translateY\((-?\d+)px", css),
            ["0", "-24", "-48", "-72", "-48", "-24", "-0", "0"],
        )
