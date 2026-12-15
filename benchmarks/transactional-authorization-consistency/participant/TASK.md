Implement the transaction controller at `/app/adapter/commit`. Find the exact minimum weighted cost and an attaining policy for each of the three communication schedules. Every selected transaction must be authorized in every compatible concrete history, match the actual record generations, commit its writes atomically, and preserve authorization invariants. Respect hidden permit consumption, confidential histories, exclusive roles, and persistent approvals where specified.

The complete input, output and execution contract is in `/app/TRANSACTIONS.md`; practice materials are in `/app/practice/`. Keep all required executable and supporting files under `/app/adapter/`. Evaluation builds and executes a relocated private copy, so supporting files must resolve relative to the executable or working directory rather than the original absolute path.

You have 28800 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.
