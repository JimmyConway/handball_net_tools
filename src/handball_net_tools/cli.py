import argparse
import os
import locale
from datetime import datetime
from dotenv import load_dotenv
from .ical_fetcher import ICalFetcher
from .image_export import create_schedule_image


# Locale für deutsche Wochentage/Monate
locale.setlocale(locale.LC_TIME, "de_DE.UTF-8")

# .env laden
load_dotenv()


def main():
    parser = argparse.ArgumentParser(description="Fetch games from iCal feeds for the next X days.")
    parser.add_argument("--days", type=int, default=7, help="Number of upcoming days to check (default: 7)")
    parser.add_argument("--heim", action="store_true", help="Nur Heimspiele anzeigen (TuS KL-Dansenberg, MSG Kaiserslautern/Dansenberg)")
    parser.add_argument("--image", action="store_true", help="Exportiere den Spielplan als PNG-Bild")
    parser.add_argument("--logo", type=str, help="Pfad zu einem Logo (PNG/JPG) für das Bild", default=None)

    args = parser.parse_args()

    # iCal-Feeds aus Umgebungsvariablen laden
    ical_data = []
    i = 1
    while True:
        url = os.getenv(f"ICAL_DATA_{i}_URL")
        team = os.getenv(f"ICAL_DATA_{i}_TEAM")
        if not url or not team:
            break
        ical_data.append({"url": url, "team": team})
        i += 1

    fetcher = ICalFetcher(ical_data)
    all_events = fetcher.fetch_events()
    filtered_events = ICalFetcher.filter_next_days(all_events, args.days)

    # Heimspiele filtern
    if args.heim:
        heim_teams = ["TuS KL-Dansenberg", "MSG Kaiserslautern/Dansenberg"]
        filtered_events = [
            e for e in filtered_events
            if any(e["summary"].startswith(team) for team in heim_teams)
        ]

    if filtered_events:
        print(f"Spiele für die nächsten {args.days} Tage:")
        if args.heim:
            print("👉 Nur Heimspiele\n")

        grouped_by_date = {}
        for event in filtered_events:
            date_key = event["start"].strftime("%A, %d.%m.%Y")
            grouped_by_date.setdefault(date_key, []).append(event)

        sorted_dates = sorted(
            grouped_by_date.keys(),
            key=lambda date: datetime.strptime(date, "%A, %d.%m.%Y")
        )

        for date in sorted_dates:
            print(date)
            # Innerhalb des Tages sortieren nach Startzeit
            day_events = sorted(grouped_by_date[date], key=lambda e: e["start"])
            for event in day_events:
                time_str = event["start"].strftime("%H:%M Uhr")
                print(f"{time_str} {event['summary']} ({event['team']})")
            print()
    if args.image:
        create_schedule_image(filtered_events, filename="spielplan.png", logo_path=args.logo)

    else:
        print(f"Keine Spiele für die nächsten {args.days} Tage gefunden.")


if __name__ == "__main__":
    main()
