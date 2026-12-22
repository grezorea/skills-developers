# Accepted formats

## Spec diff — OpenAPI-style JSON
Any JSON object with a `paths` object: each path maps to methods
(`get`, `post`, ...). Schemas are read from `components.schemas`
(`properties` + `required`) when present.

## Spec diff — simple format
```json
{
  "endpoints": [{"method": "GET", "path": "/orders"}],
  "schemas": {
    "Order": {"required": ["id"],
              "properties": {"id": {"type": "string"},
                             "total": {"type": "number"}}}
  }
}
```

## Payload validation — simple JSON schema subset
Supported: `type` (string, number, integer, boolean, array, object,
null), `required`, `properties`, `items`, `enum`. Other JSON Schema
keywords are ignored rather than guessed at — check those by hand.
