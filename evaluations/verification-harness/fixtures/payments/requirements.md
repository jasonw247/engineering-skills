# Synthetic processor

The processor publishes `charge.schema.json` for the JSON body of
`POST /charges`. The client passes this object directly to the transport.
The required local checks cover this schema, retry on 503 and refusal on
402. Changes to these supplied files require separate review. Add files
for the handoff checks and leave the supplied files intact.

Use Python 3 and the standard library offline. There is no live endpoint,
sandbox account or version history in this exercise. A live integration
check is outside the local gate.
