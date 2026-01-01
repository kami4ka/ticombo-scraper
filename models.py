"""Data models for Ticombo ticket listings."""
import csv
import json
from dataclasses import dataclass, field, asdict
from typing import List, Optional


@dataclass
class Event:
    """Represents a single event listing from Ticombo."""

    event_id: str = ""
    name: str = ""
    description: str = ""
    artist: str = ""
    datetime: str = ""
    timezone: str = ""
    venue: str = ""
    city: str = ""
    country: str = ""
    category: str = ""
    subcategory: str = ""
    available_tickets: int = 0
    start_price: float = 0.0
    avg_price: float = 0.0
    max_price: float = 0.0
    currency: str = "EUR"
    event_url: str = ""

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class EventCollection:
    """Collection of event listings with export functionality."""

    events: List[Event] = field(default_factory=list)
    _seen_ids: set = field(default_factory=set, repr=False)

    def add_event(self, event: Event) -> bool:
        """
        Add an event to the collection if not already present.

        Args:
            event: Event to add

        Returns:
            True if added, False if duplicate
        """
        if event.event_id and event.event_id in self._seen_ids:
            return False
        if event.event_id:
            self._seen_ids.add(event.event_id)
        self.events.append(event)
        return True

    def __len__(self) -> int:
        return len(self.events)

    def __iter__(self):
        return iter(self.events)

    def to_csv(self, filepath: str) -> None:
        """
        Export events to CSV file.

        Args:
            filepath: Output file path
        """
        if not self.events:
            return

        fieldnames = [
            "event_id",
            "name",
            "description",
            "artist",
            "datetime",
            "timezone",
            "venue",
            "city",
            "country",
            "category",
            "subcategory",
            "available_tickets",
            "start_price",
            "avg_price",
            "max_price",
            "currency",
            "event_url",
        ]

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for event in self.events:
                writer.writerow(event.to_dict())

    def to_json(self, filepath: str) -> None:
        """
        Export events to JSON file.

        Args:
            filepath: Output file path
        """
        data = [event.to_dict() for event in self.events]
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
