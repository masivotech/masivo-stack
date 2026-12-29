# Edge cases

Pick what the change can reach. For each one, decide the right behaviour first, then run it.

**Values**
- Missing, null, empty, only spaces, zero, negative
- One, the limit, one past the limit, very large
- Duplicates, wrong order, wrong type
- Text: accents, emoji, right-to-left, quotes, line breaks, very long
- Numbers: rounding, overflow, money, not-a-number
- Time: time zones, clock changes, month ends, leap days, a clock that moves back

**Collections and paging**
- No items, one item, exactly one page, last page
- An item added or removed while reading

**Order and timing**
- The same request twice, and twice at once
- Two people changing the same record
- Replies arriving out of order
- Cancelled or closed halfway
- Two values read at different moments and assumed to match

**Failure**
- Timeout, connection lost, error reply, broken or partial reply
- Failure after some of the writes: what is left behind?
- Disk full, file missing, file locked, no permission
- Retry after a success that looked like a failure

**Access**
- Not signed in, expired session, wrong role
- Someone else's id in the request
- Untrusted text reaching a query, command, path, page or log
- Secrets in logs, errors or URLs

**Old and new together**
- Data saved by the previous version
- Old client with new server, and the reverse, during a rollout
- Undo after new data has been written
- Setting missing, or feature switched off

**Environment**
- Windows, macOS and Linux paths and line endings
- Oldest supported version of the language, browser or system
- Slow machine, slow network, first run with no cache

**Interface**
- Keyboard only, screen reader, zoomed in, narrow screen
- Loading, empty and error states
- Double click, back button, refresh halfway
