# Bank Statement Transaction Code Reference Lookups

## Source Basis

The task UI BankTransactionCodesVO list bindings resolve meanings through CeLookupPVO / CeLookupPEO, backed by CE_LOOKUPS and filtered by LookupType. The import-facing VO serializes codes, not transient display fields. The EO validates CE_TRX_TYPE and YES_NO; ISO membership has no reviewed EO lookup validator. Source IDs: SRC-UI-VO, SRC-LOOKUP-VO, SRC-LOOKUP-EO, SRC-LOOKUP-SEEDS, SRC-PRIMARY-EO, SRC-SERVICE-AM-IMPL.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_transaction_type | TrxType is supplied for create or update | CE_TRX_TYPE seed code/meaning mapping; target membership remains application validated | No standalone public GET established; authoritative EO ListValidationBean during the governed FSM import | LookupCode and Meaning | Preserve an explicit code; normalize only an unambiguous case-insensitive exact source-backed meaning; extensible domain | TrxType package code | Clarify ambiguous labels; unknown explicit codes retain environment-validation uncertainty; Fusion invalid-value errors stop the attempt |
| resolve_seeded_flag | SeededFlag is explicitly supplied | YES_NO system-controlled seed mapping | No external request; exact reviewed Y/N code/meaning contract | LookupCode and Meaning | Exact code or unambiguous Yes/No meaning; serialize Y or N | SeededFlag | Reject values outside Y/N and reviewed meanings |
| resolve_iso_domain | Domain is newly supplied or changed | CE_DOMAIN pinned seed snapshot below (SRC-LOOKUP-SEEDS) | Local bundled e2e-adapter.json; no external request | LookupCode and Meaning | Trimmed case-insensitive exact seed code or unambiguous exact seed meaning to canonical code | Domain | Stop nonblank values absent from this field snapshot; ask for a listed code or an evidence-backed snapshot update |
| resolve_iso_family | Family is newly supplied or changed | CE_FAMILY pinned seed snapshot below (SRC-LOOKUP-SEEDS) | Local bundled e2e-adapter.json; no external request | LookupCode and Meaning | Trimmed case-insensitive exact seed code or unambiguous exact seed meaning to canonical code | Family | Stop nonblank values absent from this field snapshot; ask for a listed code or an evidence-backed snapshot update |
| resolve_iso_subfamily | SubFamily is newly supplied or changed | CE_SUBFAMILY pinned seed snapshot below (SRC-LOOKUP-SEEDS) | Local bundled e2e-adapter.json; no external request | LookupCode and Meaning | Trimmed case-insensitive exact seed code or unambiguous exact seed meaning to canonical code | SubFamily | Stop nonblank values absent from this field snapshot; ask for a listed code or an evidence-backed snapshot update |

## Conditional Reference Boundaries

| Gap ID | Applicable Fields | Runtime Result |
|---|---|---|
| RESOLVER-DOMAIN | Domain | Verify supplied nonblank values against the bundled CE_DOMAIN seed snapshot; preserve unrequested raw baseline values |
| RESOLVER-FAMILY | Family | Verify supplied nonblank values against the bundled CE_FAMILY seed snapshot; preserve unrequested raw baseline values |
| RESOLVER-SUBFAMILY | SubFamily | Verify supplied nonblank values against the bundled CE_SUBFAMILY seed snapshot; preserve unrequested raw baseline values |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| ISO code is absent from the pinned seed snapshot | Stop the affected request as unsupported by this snapshot; do not call it an invalid Oracle value. The lookup remains extensible; require an evidence-backed list update before using an extension |
| ISO value is unrequested on update | Preserve its raw baseline representation; do not normalize an existing label into a code |
| Only a read-only extraction PVO or a cash transaction REST resource is known | Do not substitute it for a supported setup lookup or write API |
| Supplied ISO input has no unique static match, or the bundled snapshot is missing or inconsistent | Ask for a listed code or an evidence-backed snapshot update; do not generate an affected candidate |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BTCC.CHECK_REFERENCES | decision | 20 | evaluate_result | resolved->BTCC.CHECK_DEPENDENCIES;not_required->BTCC.CHECK_DEPENDENCIES;blocked->RETURN_ISSUES | BTCC.VALIDATE_INPUT | stop | Evaluate required source-backed reference evidence without inventing an external call |

## Pinned ISO Seed Snapshot

Source: SRC-LOOKUP-SEEDS, fin/ce/db/data/FinCeSharedSetup/CeLookupTypeSD.xml.
Source SHA-256: `2babc8fd0a19271434c1a58a00a7a6b7a953701d0ec5769df261ebd40d61f19f`.
Captured ADE label: `FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261130.1801.S`.
This is a development seed snapshot, not proof of exact 26.10 seed equivalence or selected-environment eligibility. Static code membership replaces external ISO verification. All source rows are enabled with SetId=0; source dates are not reinterpreted or used to claim target eligibility. Fusion remains authoritative for deployed enablement, dates and unevidenced application rules. No hierarchy is inferred between the three independent lists. Optional blank values keep their existing behavior; no ISO default is introduced.

### CE_DOMAIN (11)

| Code | Seed meaning |
|---|---|
| ACMT | Account Management |
| CAMT | Cash Management |
| CMDT | Commodities |
| DERV | Derivatives |
| FORX | Foreign Exchange |
| LDAS | Loans, Deposits null |
| PMET | Precious Metal |
| PMNT | Payments |
| SECU | Securities |
| TRAD | Trade Services |
| XTND | Extended Domain |

### CE_FAMILY (62)

| Code | Seed meaning |
|---|---|
| ACCB | Account Balancing |
| ACOP | Additional Miscellaneous Credit Operations |
| ADOP | Additional Miscellaneous Debit Operations |
| BLOC | Blocked Transactions |
| CAPL | Cash Pooling |
| CASH | Miscellaneous Securities Operations |
| CCRD | Customer Card Transactions |
| CLNC | Clean Collection |
| CNTR | Counter Transactions |
| COLC | Custody Collection |
| COLL | Collateral Management |
| CORP | Corporate Action |
| CSLN | Consumer Loans |
| CUST | Custody |
| DCCT | Documentary Credit |
| DLVR | Delivery |
| DOCC | Documentary Collection |
| DRFT | Drafts |
| FORC | Lack |
| FTDP | Fixed Term Deposits |
| FTLN | Fixed Term Loans |
| FTUR | Futures |
| FWRD | Forwards |
| GUAR | Guarantees |
| ICCN | Issued Cash Concentration Transactions |
| ICDT | Issued Credit Transfers |
| ICHQ | Issued Cheques |
| IDDT | Issued Direct Debits |
| LBOX | Lockbox Transactions |
| LFUT | Listed Derivatives - Futures |
| LOCT | Stand-By Letter Of Credit |
| LOPT | Listed Derivatives - Options |
| MCOP | Miscellaneous Credit Operations |
| MCRD | Merchant Card Transactions |
| MDOP | Miscellaneous Debit Operations |
| MGLN | Mortgage Loans |
| NDFX | Nondeliverable |
| NSET | Nonsettled |
| NTAV | Not Available |
| NTDP | Notice Deposits |
| NTLN | Notice Loans |
| OBND | OTC Derivatives - Bonds |
| OCRD | OTC Derivatives - Credit |
| OEQT | OTC Derivatives - Equity |
| OIRT | OTC Derivatives - Interest Rates |
| OPCL | Opening and Closing |
| OPTN | Options |
| ORA_IRCT | Issued Real-time Credit Transfer |
| ORA_LOCC | Letter of Credit |
| ORA_RRCT | Received Real-time Credit Transfer |
| OSED | OTC Derivatives - Structured Exotic Derivatives |
| OSWP | OTC Derivatives - Swaps |
| OTHB | CSD Blocked transactions |
| OTHR | Other |
| RCCN | Received Cash Concentration Transactions |
| RCDT | Received Credit Transfers |
| RCHQ | Received Cheques |
| RDDT | Received Direct Debits |
| SETT | Trade, Clearing and Settlement |
| SPOT | Spots |
| SWAP | Swaps |
| SYDN | Syndication |

### CE_SUBFAMILY (230)

| Code | Seed meaning |
|---|---|
| ACCC | Account Closing |
| ACCO | Account Opening |
| ACCT | Account Transfer |
| ACDT | ACH Debit |
| ACON | ACH Concentration |
| ACOR | ACH Corporate Trade |
| ADBT | ACH Credit |
| ADJT | Adjustments (Generic) |
| APAC | ACH Preauthorized |
| ARET | ACH Return |
| AREV | ACH Reversal |
| ARPD | ARP Debit |
| ASET | ACH Settlement |
| ATXN | ACH Transaction |
| AUTT | Automatic Transfer |
| BACT | Branch Account Transfer |
| BBDD | SEPA B2B Direct Debit |
| BCDP | Branch Deposit |
| BCHQ | Bank Cheque |
| BCKV | Back Value |
| BCWD | Branch Withdrawal |
| BIDS | Repurchase Offer/Issuer Bid/Reverse Rights |
| BKFE | Bank Fees |
| BONU | Bonus Issue or Capitalization Issue |
| BOOK | Internal Book Transfer |
| BPUT | Put Redemption |
| BROK | Brokerage Fee |
| BSBC | Sell Buy Back |
| BSBO | Buy Sell Back |
| CAJT | Credit Adjustments (Generic) |
| CAPG | Capital Gains Distribution |
| CASH | Cash Letter |
| CCCH | Certified Customer Cheque |
| CCHQ | Cheque |
| CDIS | Controlled Disbursement |
| CDPT | Cash Deposit |
| CHAR | Charge/Fees |
| CHKD | Check Deposit |
| CHRG | Charges (Generic) |
| CLAI | Compensation/Claims |
| CLCQ | Circular Cheque |
| CMBO | Corporate Mark Broker Owned |
| CMCO | Corporate Mark Client Owned |
| COAT | Corporate Own Account Transfer |
| COME | Commission Excluding Taxes (Generic) |
| COMI | Commission Including Taxes (Generic) |
| COMM | Commission (Generic) |
| COMT | Nontaxable Commissions (Generic) |
| CONV | Conversion |
| CPRB | Corporate Rebate |
| CQRV | Cheque Reversal |
| CRCQ | Crossed Cheque |
| CROS | Cross Trade |
| CSHA | Cash Letter Adjustment |
| CSLI | Cash In Lieu |
| CWDL | Cash Withdrawal |
| DAJT | Debit Adjustments (Generic) |
| DDFT | Discounted Draft |
| DDWN | Drawdown |
| DECR | Decrease in Value |
| DMCG | Draft Maturity Change |
| DMCT | Domestic Credit Transfer |
| DPST | Deposit |
| DRAW | Drawing |
| DRIP | Dividend Reinvestment |
| DTCH | Dutch Auction |
| DVCA | Cash Dividend |
| DVOP | Dividend Option |
| EQBO | Equity Mark Broker Owned |
| EQCO | Equity Mark Client Owned |
| ERTA | Exchange Rate Adjustment |
| ERWA | Lending Income |
| ERWI | Borrowing Fee |
| ESCT | SEPA Credit Transfer |
| ESDD | SEPA Core Direct Debit |
| EXOF | Exchange |
| EXRI | Call On Intermediate Securities |
| EXWA | Warrant Exercise/Warrant Conversion |
| FCDP | Foreign Currencies Deposit |
| FCTA | Factor Update |
| FCWD | Foreign Currencies Withdrawal |
| FEES | Fees (Generic) |
| FICT | Financial Institution Credit Transfer |
| FIDD | Financial Institution Direct Debit Payment |
| FIOA | Financial Institution Own Account Transfer |
| FLTA | Float Adjustment |
| FRZF | Freeze Of Funds |
| FUCO | Futures Commission |
| FUTU | Future Variation Margin |
| FWBC | Forwards Broker Owned Collateral |
| FWCC | Forwards Client Owned Collateral |
| GEN1 | Withdrawal/Distribution |
| GEN2 | Deposit/Contribution |
| ICCT | Intra Company Transfer |
| INFD | Fixed Deposit Interest Amount |
| INSP | In Specie or Share Exchange |
| INTR | Interest Payment |
| ISSU | Depositary Receipt Issue |
| LBCA | Credit Adjustment |
| LBDB | Debit |
| LBDP | Deposit_1 |
| LIQU | Liquidation Dividend / Liquidation Payment |
| MARG | Margin Payments |
| MCAL | Full Call / Early Redemption |
| MGCC | Margin Client Owned Cash Collateral |
| MIXD | Mixed Deposit |
| MNFE | Management Fees |
| MRGR | Merger |
| MSCD | Miscellaneous Deposit |
| NETT | Netting |
| NPCC | Nonpresented Circular Cheques |
| NSYN | Nonsyndicated |
| NTAV | Not Available |
| ODFT | Overdraft |
| ODLT | Odd Lot Sale/Purchase |
| OODD | One-Off Direct Debit |
| OPBC | Option Broker Owned Collateral |
| OPCC | Option Client Owned Collateral |
| OPCQ | Open Cheque |
| ORA_COMD | Commercial Deposit |
| ORA_CQRN | Cheque Return |
| ORA_FXCT | Foreign Exchange |
| ORCQ | Order Cheque |
| OTCC | Over-the-Counter Central Counterparty Clearing House |
| OTCG | Over-the-Counter |
| OTCN | Over-the-Counter Noncentral Counterparty Clearing House |
| OTHR | Other |
| OVCH | Overdraft Charge |
| OWNE | External Account Transfer |
| OWNI | Internal Account Transfer |
| PADD | Preauthorized Direct Debit |
| PAIR | Pair-Off |
| PCAL | Partial Redemption With Reduction Of Nominal Value |
| PLAC | Placement |
| PMDD | Direct Debit Payment |
| PORT | Portfolio Move |
| POSC | Credit Card Payment |
| POSD | Point-of-Sale (POS) Payment - Debit Card |
| POSP | Point-of-Sale (POS) Payment |
| PPAY | Principal Payment |
| PRCT | Priority Credit Transfer |
| PRDD | Reversal Due To Payment Reversal |
| PRIN | Interest Payment with Principles |
| PRIO | Priority Issue |
| PRUD | Principal Pay-down/pay-up |
| PSTE | Posting Error |
| RCDD | Direct Debit: Reversal due to a Payment Cancellation Request |
| REAA | Redemption Asset Allocation |
| REDM | Redemption |
| REPU | Repurchase |
| RESI | Futures Residual Amount |
| RHTS | Rights Issue/Subscription Rights/Rights Offer |
| RIMB | Reimbursement (Generic) |
| RNEW | Renewal |
| RPCR | Reversal Due To Payment Cancellation Request |
| RPMT | Repayment |
| RRTN | Reversal Due To Payment Return |
| RVPO | Reverse Repurchase |
| RVSL | Reversal |
| RWPL | Redemption Withdrawing Plan |
| SABG | Settlement Against Bank Guarantee |
| SALA | Payroll/Salary Payment |
| SDVA | Same Day Value Credit Transfer |
| SECB | Securities Borrowing |
| SECL | Securities Lending |
| SHPR | Equity Premium Reserve |
| SLBC | Lending Broker Owned Cash Collateral |
| SLCC | Lending Client Owned Cash Collateral |
| SMRT | Smart-Card Payment |
| SOSE | Settlement Of Sight Export Document |
| SOSI | Settlement Of Sight Import Document |
| SSPL | Subscription Savings Plan |
| STAC | Settlement After Collection |
| STAM | Stamp Duty |
| STDO | Standing Order |
| STLM | Settlement |
| STLR | Settlement Under Reserve |
| SUAA | Subscription Asset Allocation |
| SUBS | Subscription |
| SWAP | Swap Payment |
| SWBC | Swap Broker Owned Collateral |
| SWCC | Client Owned Collateral |
| SWEP | Sweep |
| SWFP | Final Payment |
| SWIC | Switch |
| SWPP | Partial Payment |
| SWRS | Reset Payment |
| SWUF | Upfront Payment |
| SYND | Syndicated |
| TAXE | Taxes (Generic) |
| TBAC | TBA closing |
| TCDP | Travelers Cheques Deposit |
| TCWD | Travelers Cheques Withdrawal |
| TEND | Tender |
| TOPG | Topping |
| TOUT | Transfer Out |
| TRAD | Trade |
| TREC | Tax Reclaim |
| TRFE | Transaction Fees |
| TRIN | Transfer In |
| TRPO | Triparty Repurchase |
| TRVO | Triparty Reverse Repurchase |
| TTLS | Treasury Tax And Loan Service |
| TURN | Turnaround |
| UDFT | Dishonored or Unpaid Draft |
| UNCO | Underwriting Commission |
| UPCQ | Unpaid Cheque |
| UPCT | Unpaid Card Transaction |
| UPDD | Reversal Due To Return/Unpaid Direct Debit |
| URCQ | Cheque Under Reserve |
| URDD | Direct Debit Under Reserve |
| VALD | Value Date |
| VCOM | Credit Transfer With Agreed Commercial Information |
| WITH | Withholding Tax |
| XBCP | Cross-Border Credit Card Payment |
| XBCQ | Foreign Cheque |
| XBCT | Cross-Border Credit Transfer |
| XBCW | Cross-Border Cash Withdrawal |
| XBDD | Cross-Border Direct Debit |
| XBRD | Cross-Border |
| XBSA | Cross-Border Payroll/Salary Payment |
| XCHC | Exchange Traded CCP |
| XCHG | Exchange Traded |
| XCHN | Exchange Traded Noncentral Counterparty Clearing House |
| XICT | Cross-Border Intra Company Transfer |
| XPCQ | Unpaid Foreign Cheque |
| XRCQ | Foreign Cheque Under Reserve |
| XSTD | Cross-Border Standing Order |
| YTDA | YTD Adjustment |
| ZABA | Zero Balancing |

