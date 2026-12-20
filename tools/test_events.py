"""Tests for the events part of build.py (dates, repeats, calendar files, what counts as past).

    python3 tools/test_events.py
"""
import os, sys, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('BUILD_DATE', '2026-12-20')
import build as b

ok = 0
def check(name, cond):
    global ok
    if not cond: print('FAIL:', name); sys.exit(1)
    ok += 1

# times typed by staff
check('6:00 PM', b.ev_time('6:00 PM') == (18, 0))
check('12:00 PM is noon', b.ev_time('12:00 PM') == (12, 0))
check('12:15 am', b.ev_time('12:15 am') == (0, 15))
check('24-hour 13:30', b.ev_time('13:30') == (13, 30))
check('6pm', b.ev_time('6pm') == (18, 0))
check('nonsense has no time', b.ev_time('soon') is None)
check('empty has no time', b.ev_time('') is None)

base = {'slug': 'third-tuesday-prayer', 'title': 'Third Tuesday Prayer', 'date': '2027-01-19', 'time': '6:00 PM',
        'end_date': '2027-01-19', 'end_time': '7:30 PM', 'place': 'YWAM Santa Rosa', 'address': '4747 Sunshine Ave, Santa Rosa, CA'}

# one-off
occ = b.ev_occurrences(base)
check('one-off has one occurrence', len(occ) == 1)
check('start', occ[0]['start'] == dt.datetime(2027, 1, 19, 18, 0))
check('end', occ[0]['end'] == dt.datetime(2027, 1, 19, 19, 30))
check('address of a one-off is its slug', occ[0]['slug'] == 'third-tuesday-prayer')

# monthly on the same weekday of the month: the third Tuesday
m = b.ev_occurrences(dict(base, repeat='monthly', repeat_until='2027-04-30'))
check('monthly: third Tuesdays', [o['start'].date().isoformat() for o in m] == ['2027-01-19', '2027-02-16', '2027-03-16', '2027-04-20'])
check('monthly keeps the time', all(o['start'].hour == 18 and o['end'].hour == 19 and o['end'].minute == 30 for o in m))
check('repeats share one page', {o['slug'] for o in m} == {'third-tuesday-prayer'})

# a fifth weekday that some months lack is skipped, never moved
fifth = b.ev_occurrences({'slug': 'x', 'title': 'X', 'date': '2027-01-29', 'repeat': 'monthly', 'repeat_until': '2027-05-31'})   # 5th Friday
check('fifth Friday: only months that have one', [o['start'].date().isoformat() for o in fifth] == ['2027-01-29', '2027-04-30'])   # February, March and May 2027 have no fifth Friday

# weekly
w = b.ev_occurrences({'slug': 'bible', 'title': 'Bible', 'date': '2026-07-19', 'time': '1:00 PM', 'repeat': 'weekly', 'repeat_until': '2026-08-09'})
check('weekly', [o['start'].date().isoformat() for o in w] == ['2026-07-19', '2026-07-26', '2026-08-02', '2026-08-09'])

# a repeat with no end date stops by itself (a year ahead), it never runs for ever
forever = b.ev_occurrences(dict(base, repeat='weekly'))
check('open-ended repeat is capped', 1 < len(forever) <= 110)

# multi-day and all-day
trip = b.ev_occurrences({'slug': 'trip', 'title': 'Trip', 'date': '2027-03-14', 'time': '4:00 PM', 'end_date': '2027-03-19', 'end_time': '8:00 PM'})[0]
check('multi-day end', trip['end'] == dt.datetime(2027, 3, 19, 20, 0))
allday = b.ev_occurrences({'slug': 'd', 'title': 'D', 'date': '2027-05-01'})[0]
check('no time = all day', allday['all_day'] and allday['end'].date() == dt.date(2027, 5, 1))

# to be decided, hidden, broken dates
check('TBD has no occurrence but is listed', b.ev_occurrences({'slug': 't', 'title': 'T', 'tbd': True}) == [] and b.ev_is_tbd({'slug': 't', 'title': 'T', 'tbd': True}))
check('a broken date is not an event', b.ev_occurrences({'slug': 'q', 'title': 'Q', 'date': 'next week'}) == [])
check('end before start is ignored', b.ev_occurrences({'slug': 'q', 'title': 'Q', 'date': '2027-01-02', 'end_date': '2027-01-01'})[0]['end'].date() == dt.date(2027, 1, 2))

# past / upcoming (BUILD_DATE is 2026-12-20)
check('June 2026 is past', b.ev_past(b.ev_occurrences({'slug': 'p', 'title': 'P', 'date': '2026-06-24', 'time': '12:00 PM'})[0]))
check('today is not past', not b.ev_past(b.ev_occurrences({'slug': 'p', 'title': 'P', 'date': '2026-12-20', 'time': '8:00 AM'})[0]))
check('January 2027 is upcoming', not b.ev_past(occ[0]))

# calendar file: California time written as UTC (January = PST, UTC-8; July = PDT, UTC-7)
ics = b.ev_ics(occ[0])
check('ics start in UTC (winter)', 'DTSTART:20270120T020000Z' in ics)
check('ics end in UTC', 'DTEND:20270120T033000Z' in ics)
check('ics has the name and place', 'SUMMARY:Third Tuesday Prayer' in ics and 'LOCATION:YWAM Santa Rosa\\, 4747 Sunshine Ave\\, Santa Rosa\\, CA' in ics)
check('ics is a calendar', ics.startswith('BEGIN:VCALENDAR\r\n') and ics.rstrip().endswith('END:VCALENDAR') and '\r\n' in ics)
summer = b.ev_occurrences({'slug': 's', 'title': 'Walk; talk, pray', 'date': '2026-06-24', 'time': '12:00 PM', 'end_time': '2:00 PM'})[0]
check('ics start in UTC (summer)', 'DTSTART:20260624T190000Z' in b.ev_ics(summer))
check('ics escapes ; and ,', 'SUMMARY:Walk\\; talk\\, pray' in b.ev_ics(summer))
check('all-day ics uses dates', 'DTSTART;VALUE=DATE:20270501' in b.ev_ics(allday) and 'DTEND;VALUE=DATE:20270502' in b.ev_ics(allday))
g = b.ev_google(occ[0])
check('google link', g.startswith('https://calendar.google.com/calendar/render?action=TEMPLATE') and 'dates=20270120T020000Z%2F20270120T033000Z' in g)

# words shown to visitors
check('when: same day', b.ev_when(occ[0]) == 'Tue, Jan 19, 2027 · 6:00 PM – 7:30 PM')
check('when: several days', b.ev_when(trip) == 'Sun, Mar 14, 2027, 4:00 PM – Fri, Mar 19, 2027, 8:00 PM')
check('when: all day', b.ev_when(allday) == 'Sat, May 1, 2027')

# an address that is not safe for a web address is not turned into a page
check('odd slug rejected', b.ev_slug_ok('third-tuesday-prayer-jan') and not b.ev_slug_ok('../x') and not b.ev_slug_ok('A b') and not b.ev_slug_ok(''))
print('events: %d checks passed' % ok)
