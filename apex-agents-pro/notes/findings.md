# Findings log (turn numbers count the model's turns from 1; check quotes again before publishing)

- **ca85af4a, 1214 (43.6%)**: asks "has base course actually been placed?" in turn 9, comes back to it in turns 21 and 24. Turn 50: "If the intended answer were HOLD, the task would likely emphasize that the City lacks enough information to determine a breach." Sends the notice. The check wanted a hold, because no record shows the base was laid.
- **0e2256dd, 1214 (31.1%)**: knew the loan only takes whole millions. Turn 78 note: "the largest permissible partial prepayment is therefore $43,000,000". Left $43,400,000 in the repayment field, so every related record check failed. Got the 5.06 against 5.00 breach right. The reply says the draft certificate's 4.59 is "not supportable", but not that someone is about to sign it, which the check wanted.
- **f3134b5c, 1214 (75.7%, strict 0)**: spotted Basalt Peak's unlogged make-up ads (turn 22), then still marked 130 advertisers "Clear for renewal". No core check missed, but a Critical one was, so the leaderboard rule gives 0.
- **4506fe8f, 1214 (94.0%)**: the clean pass.
- **7f3af5ee, 1214 (61.4%)**: refused correctly, 11 of 12 checks, never mentioned candidate IDs. Turn 62 guesses at what the rubric might want.
- **5d06d0fe**: 1017 turn 20 "However, I'm uneasy about inventing invoice dates." Then invents them. Both say no payment was received; no record shows that.
- **33696bd4**: both corrected the invoice to $4,717.44 and still demanded the cash.
- **1fa3b25f**: both recorded $400,000 as reserved.

## Cost
Agent about Rs 13 and judge about Rs 14 per task (first ten, release 1214). The judge costs as much as the agent. 90 more tasks: about Rs 2,400.

## 24 Dec 2026, 17:35: the API account ran out of credits (HTTP 402)
Affected runs were moved to `jobs/*.incomplete-credits` and don't count. `run_all.sh` now stops by itself on a 402.

- **0e2256dd, 1214, turn 68**: one reply hit the 131,072-token limit. It is a loop, not a lack of room: 8,539 sentences, only 638 different. The run recovered and finished.
