# QA Report and Known Limitations
## Verified
- The report PDF was rendered page by page and checked visually. Body (Introduction → Conclusion) ≈ 13 pages, within the 10–15 page limit; the appendices are optional.
- The instructor's template headings 1–9 and its header/footer are preserved; the cover was filled in from the template.
- 14 diagrams are embedded in the PDF (4 in the body, the rest in Appendix F) and are also provided separately as PNG and SVG.
- The cost workbook uses live formulas; the report figures come from the same model (`build/cost_results.json`).
- The MVP passes 15/15 tests; the presentation has 17 slides, each with speaker notes.

## Honest limitations
- **Pricing:** the eu-central-1 price tables could not be read automatically. Prices are generic/US-East figures from official pages multiplied by a 1.10 regional factor, plus documented assumptions. **Check them in the AWS Pricing Calculator before submitting.**
- **SLA figures** were read from the AWS SLA pages on 11 Dec 2026. The Bedrock value is implied.
- **The Canva cover** was not accessible, so the template cover was used instead.
- **The submission date 14.12.2026** on the cover is a placeholder; change it if needed.
- Nothing was deployed, purchased or benchmarked; every performance figure is a target or assumption.
- The previous report's images were reviewed. One original concept image is reused in Appendix H; the others were not used.
- Minor: in diagram 03, the OIDC label sits close to the title.
