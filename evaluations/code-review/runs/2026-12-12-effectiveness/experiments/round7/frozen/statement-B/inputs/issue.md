# 58  Statement lines for download and mail

download(entries, account, options) and mail(entries, account, options, mailer)
produce the same lines. Include only posted entries for the account, oldest
first by integer posted_at. Entries posted at the same time keep their input
order. Render each line as "<posted_at> <amount>", with the integer cent
amount as a signed decimal with two places, such as 1250 -> 12.50 and
-5 -> -0.05.

options may set max_lines, a nonnegative integer, default 200. Zero means no
lines. Neither function may change entries or options.

mail calls mailer.send(account, lines) exactly once, including when there are
no lines, and returns the lines. The existing download signature is public.
