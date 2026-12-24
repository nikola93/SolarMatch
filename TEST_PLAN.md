# Test plan

Today: four backend tests (one winner, address protection, money, two accepts at once)
and three frontend tests (the quote schema, pasting into a numeric input).

## What I would test next

1. **Own data only.** The one rule from the brief without a test. A homeowner asking for
   another homeowner's project or quotes, and an installer asking for another installer's
   quote, must get 404, the same answer as for an id that does not exist.
2. **Wrong role and no session.** An installer calling a homeowner endpoint gets 403, and
   a caller without a session gets 401. One test over every route, so a new endpoint
   cannot be added without a guard.
3. **A quote submitted while the project is being accepted.** The second race on the
   project row: the quote must end up either declined or refused, never pending on a
   closed project.
4. **Only a pending quote changes.** Editing or withdrawing an accepted, declined or
   withdrawn quote is refused.
5. **The count matches the comparison.** A withdrawn quote is in neither the number on
   the project list nor the compare page.
6. **Frontend: the compare page.** The lowest price, lowest price per watt and longest
   warranty are marked on the right columns, including a tie.

## Flows that deserve an end-to-end test

1. **The whole deal.** A homeowner creates a project, two installers quote, the homeowner
   compares and accepts one. The winner sees "accepted" and the street address; the
   other sees "declined" and no address.
2. **Accepting a quote that changed.** The installer edits the price while the homeowner
   has the compare page open. Accept is refused, the page shows the new price, and a
   second accept works.

## By hand before a release

- A fresh clone: copy `.env.example`, `docker compose up`, load the demo data, log in
  as each demo account.
- The compare page with many quotes: sideways scroll, the label column stays in place.
- Each form with empty, pasted and out-of-range values: the messages are clear and sit
  under the right field.
- Log out in one tab, then act in another: the action fails with a visible error and
  nothing looks saved.
- Open the app with the server stopped: the "server down" page appears, and Retry works
  once the server is back.
