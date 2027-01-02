from datetime import date, timedelta


def keep(dates, today, daily=7, weekly=4, monthly=6):
    dates = list(dates)
    result = {d for d in dates if d > today}
    past = [d for d in dates if d <= today]
    result.update(d for d in past if (today - d).days <= daily)
    weeks, months = {}, {}
    for d in past:
        week = today.isocalendar()[1] - d.isocalendar()[1]
        month = today.month - d.month
        if 0 <= week < weekly:
            weeks[week] = d
        if 0 <= month < monthly:
            months[month] = d
    result.update(weeks.values())
    result.update(months.values())
    return sorted(result)
