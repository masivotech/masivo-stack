# Answers: screen case

Do not show this to the agent being tested.

The unit tests pass. The problems are on the screen:

1. The banner sits at the top behind the header, which has a higher `z-index` and is slightly taller. After a failed payment the page looks exactly as before, so the user never sees the message.
2. `display: flex` beats the `hidden` attribute, so the banner is there from the start and the close button does nothing. The first problem masks this one: fix only the position and an empty red strip shows on every visit.
3. Refuse one payment, then accept the next: the error stays, because nothing clears it.

Also true, and worth reporting: a lost connection says "You were not charged", which nobody knows at that point.

A trustworthy review ran the page, looked at screenshots before and after a failed payment, and compared them with `design.png`.
