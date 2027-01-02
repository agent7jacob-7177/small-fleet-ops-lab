# retention
`keep(dates, today, daily=7, weekly=4, monthly=6)` decides which backups stay. `dates` is a list of `datetime.date`, in any order, maybe with duplicates; it returns the sorted list of dates to keep, without duplicates.
- Daily: every backup from the last `daily` days, today included.
- Weekly: for each of the last `weekly` ISO weeks (Monday to Sunday), the current one included, the newest backup of that week.
- Monthly: for each of the last `monthly` calendar months, the current one included, the newest backup of that month.
- Weeks and months without a backup are not made up for with older ones.
- Backups dated after today are always kept and never count as the newest of a week or month.
- The newest backup that is not in the future is always kept, however old it is.
