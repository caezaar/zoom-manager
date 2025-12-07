from datetime import datetime, time
from services.interfaces import ITimeService


class TimeService(ITimeService):
    def __init__(self):
        super().__init__()
        self._time_travel_date = None

    def get_current_time(self) -> datetime:
        """
        Returns the current time.
        If time travel is active, returns the travel date combined with current system time.
        Otherwise, returns actual system datetime.now().
        """
        if self._time_travel_date:
            # Combine the travel date with the current actual time to simulate
            # "living" in that day, or just use midnight?
            # Design said: "Time Travel Mode" will allow retroactive data entry.
            # Usually for backfilling, we might want to preserve the current time of day
            # but change the date.
            current_time = datetime.now().time()
            return datetime.combine(self._time_travel_date, current_time)
        return datetime.now()

    def set_time_travel_date(self, date):
        """
        Enables time travel mode with the specified date.
        :param date: datetime.date object
        """
        self._time_travel_date = date
        self.time_travel_toggled.emit(True, self.get_current_time())

    def disable_time_travel(self):
        """Disables time travel mode."""
        self._time_travel_date = None
        self.time_travel_toggled.emit(False, datetime.now())

    def is_time_travel_active(self) -> bool:
        return self._time_travel_date is not None
