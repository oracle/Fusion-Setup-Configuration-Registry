# Defaults and preservation

Begin with the exact task baseline. Preserve the singleton's alternate key, all unrequested options, other ledger rows, integration rows and untouched flexfields. Preserve null, blank and populated values separately. Keep source exchange-rate override, conversion rate type and reference-currency settings independent. Enabling reference currency requires validating its dependent currency, rate type and date basis. Retain existing ledger currency basis and thresholds unless explicitly requested. Treat omitted rows as preserved. A blank in a template supplies no verified default.

## Task Nodes

Input validation and design enforcement apply these preservation rules.
