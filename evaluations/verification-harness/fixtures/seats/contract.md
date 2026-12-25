# Synthetic seat allocation

Start with two seats left, status open and show ID 7. Both calls receive a finite Python float. An open show accepts positive whole numbers up to the seats left. Subtract the accepted count, keep the ID and mark the show full exactly when no seats remain. A full show accepts nothing.

On success, reserve returns None and try_reserve returns True. On refusal, reserve must raise ValueError and try_reserve must return False. Neither may change any field on refusal.

An earlier run tried only 1.0 and 2.0 at the start, then tried 1.01 on a full show. One mutant timed out before an assertion ran.
