# Disclosure timing

Checked December 2026. Policies change, so read the linked page before you rely on a date.

## Common windows

| Who found it | What they usually do |
|---|---|
| The maintainer | No outside deadline. Release the fix first, then publish the advisory |
| An independent reporter | Often 90 days. Ask for their policy, and agree on a date |
| Anthropic, for findings a person validated | From January 1, 2027: 30 days for High and Critical, and 45 days for the rest. Before that, 90 days. Seven days when attackers already use the flaw. Full technical details follow 30 days after a patch ([policy change](https://www.anthropic.com/research/coordinated-vulnerability-disclosure-timelines)) |
| Anthropic's OSS Scanner, unvalidated | No deadline. If a person later validates the finding, the row above can apply from the day the maintainer hears about it |

Two people can find the same bug within days, so don't plan on a flaw staying secret for the whole window. A deadline is the latest date, not the target.

If the fix needs longer, tell the reporter early, say why and propose a date.

## Order of steps

1. Confirm the finding, and answer the reporter.
2. Create the draft advisory, and invite the reporter if they want to help.
3. Fix it in private, with a regression test. Prepare the backports.
4. Request a CVE through the draft advisory if other people depend on the package. GitHub reviews the request, which can take a few days.
5. Release the patched versions.
6. Publish the advisory right after the release. The commit is public from that moment, and it shows where the flaw was.
7. Tell people who need to act, such as a rotated key or a changed setting.
8. Add the credit, and close the thread with the reporter.

**When attackers already use it:** publish a workaround at once, even before the patch.

**When it is Low, or only hardening:** fix it in a normal pull request. It rarely needs an advisory or a CVE.
