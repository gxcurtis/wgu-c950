import re
from datetime import datetime, timedelta

class Clock:
    def __init__(self):
        self.time = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)

    def __str__(self):
        return self.time.strftime("%m/%d/%y %I:%M:%S %p")
    
    def update_time(self, hours=0, minutes=0, seconds=0):
        self.time = self.time + timedelta(seconds=seconds, minutes=minutes, hours=hours)

    def parse_time(self, time_string: str) -> datetime | None:
        time_match = re.search(
            r'\b(1[0-2]|0?[1-9]):([0-5][0-9])\s*([AP]M)\b',
            time_string,
            re.IGNORECASE
        )

        if time_match is None:
            return None

        parsed = datetime.strptime(
            time_match.group(),
            "%I:%M %p" if " " in time_match.group() else "%I:%M%p"
        )

        return self.time.replace(
            hour=parsed.hour,
            minute=parsed.minute,
            second=0,
            microsecond=0
        )

    def print_time(self):
        print(self.time.strftime("%I:%M %p"))

if __name__ == "__main__":
    clock = Clock()
    print(clock)
    clock.print_time()
    clock.update_time(hours=1, minutes=30)
    clock.print_time()
