# Associate exported band records

Start with ORA_VRM_PRICING_DIM_BAND_HDR.csv. Both ORA_VRM_PRICING_DIMENSION_BAND.csv and ORA_VRM_PRICING_DIM_BAND_HDR_TRANSLATION.csv carry ORA_VRM_PRICING_DIM_BAND_HDR.Name. Compare this field to the header Name. Report missing or ambiguous parents and retain unrelated details and translations. For translations, retain Language and SourceLang with each row. An observed association alone does not establish a portable import key.
