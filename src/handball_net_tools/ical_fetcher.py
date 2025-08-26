from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from icalendar import Calendar, prop
import requests

class ICalFetcher:
    def __init__(self, ical_data: List[Dict[str, str]]) -> None:
        """
        Initialize the ICalFetcher with a list of dictionaries containing iCal
        URLs and team names.
        """
        self.ical_data = ical_data

    def fetch_events(self) -> List[Dict[str, Any]]:
        """
        Fetch and parse events from all iCal URLs.
        """
        events = []
        for entry in self.ical_data:
            url = entry["url"]
            team_name = entry["team"]
            try:
                if url.startswith("webcal://"):
                    url = url.replace("webcal://", "https://")
                response = requests.get(url)
                response.raise_for_status()
                calendar = Calendar.from_ical(response.text)
                for component in calendar.walk("VEVENT"):
                    event = {
                        "summary": self._decode_text(component.get("summary")),
                        "start": component.get("dtstart").dt,
                        "end": component.get("dtend").dt,
                        "location": self._decode_text(component.get("location")),
                        "team": team_name,
                    }
                    events.append(event)
            except requests.exceptions.RequestException as req_error:
                print(f"HTTP-Fehler beim Abrufen der iCal-Daten von {url}: {req_error}")
            except ValueError as parse_error:
                print(f"Parsing-Fehler bei der iCal-Datenverarbeitung: {parse_error}")
        return events

    @staticmethod
    def filter_next_days(events: List[Dict[str, Any]], num_days: int) -> List[Dict[str, Any]]:
        """
        Filter events for the next `num_days` days.
        """
        today = datetime.now()
        next_days = today + timedelta(days=num_days)
        return [
            event
            for event in events
            if today.date() <= event["start"].date() <= next_days.date()
        ]

    @staticmethod
    def _decode_text(text: Any) -> Optional[str]:
        """
        Decode text fields (summary, location) to handle special characters like umlauts.
        """
        if isinstance(text, prop.vText):
            text = str(text)
        if text:
            try:
                return text.encode("latin1").decode("utf-8")
            except (UnicodeEncodeError, UnicodeDecodeError):
                return text
        return None

