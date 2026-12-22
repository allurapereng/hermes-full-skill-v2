## Parallel audit lanes (research, not implementation)

When one target is split into independent lanes ("one child on the bridge contracts, one on the node
repo"), dispatch one child per lane and give each, in its `context`:

- absolute paths of the repos/artifacts it may read, and the exact `findings/<name>.md` ledger it must write;
- the class list to pursue, copied from the program's scope text, plus the **do-not-report** exclusions;
- hard rules: read-only, no traffic to live production, no platform submission, every claim carries
  `file:line`, and an explicit "do not fabricate findings" line;
- a fixed final shape: one-line verdict (FINDING / THIN), candidate count, ledger path, three classes
  left untested.

Two lanes is usually the right number: more children on one repo duplicate the same reads and hit model
rate limits. Merge the ledgers yourself — a child reporting "nothing found" is not proof of coverage until
you have read its list of files and lines examined.

