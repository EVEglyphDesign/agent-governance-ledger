# Amendments

Breaking schema changes and maintainer changes are landed as written amendments in this
directory. Each amendment is a single Markdown file named
`YYYY-MM-DD-short-title.md` and contains:

1. **Motivation.** What problem the amendment solves.
2. **Change.** The exact schema or maintainer-list diff.
3. **Migration.** How existing rows are handled.
4. **Comment window.** The GitHub issue link opened for public comment; must remain
   open at least fourteen days before merge.
5. **Approvals.** At least three maintainer signatures listed in
   [`../MAINTAINERS.md`](../MAINTAINERS.md).

No amendment is in force until merged into `main`.
