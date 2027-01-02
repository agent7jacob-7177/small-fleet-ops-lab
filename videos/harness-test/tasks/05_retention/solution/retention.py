from datetime import date, timedelta


def keep(dates, today, daily=7, weekly=4, monthly=6):
    dates = sorted(set(dates))
    result = {d for d in dates if d > today}
    past = [d for d in dates if d <= today]
    if past:
        result.add(past[-1])
    result.update(d for d in past if (today - d).days < daily)
    monday = today - timedelta(days=today.weekday())
    weeks, months = {}, {}
    for d in past:
        week = (monday - (d - timedelta(days=d.weekday()))).days // 7
        month = (today.year - d.year) * 12 + today.month - d.month
        if week < weekly:
            weeks[week] = d
        if month < monthly:
            months[month] = d
    result.update(weeks.values())
    result.update(months.values())
    return sorted(result)
