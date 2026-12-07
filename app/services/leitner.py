from datetime import date, timedelta

BOX_INTERVALS = {1: 1, 2: 3, 3: 7, 4: 15, 5: 30}

def calculate_next_review(current_box: int, remembered: bool) -> tuple[int, date]:
    new_box = min(current_box + 1, 5) if remembered else 1
    next_date = date.today() + timedelta(days=BOX_INTERVALS[new_box])
    return new_box, next_date