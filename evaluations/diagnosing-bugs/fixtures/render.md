# Render incident (synthetic)

The warm render used to take about 70 ms. Customers report slower renders
since Tuesday. Support suspects the new parser. We restarted the workers and
switched the parser back at the same time. These lab runs are all we have. No source
or pre-Tuesday run logs are available.

Each number is elapsed milliseconds for the same page, same machine, no
concurrency, identical timer around rendering. Each cold run clears the cache
first. Each warm run starts after the same priming request. The warm rows
are paired trials with alternating execution order. In repeat trials without
a build change, warm differences of up to 6 ms in either direction are common.
