# Priva business plan

## 1. Executive summary

Priva is a local-first privacy layer for people and organizations that use cloud AI with sensitive documents. It detects and replaces common personal data, credentials, financial identifiers, and other sensitive spans before a document is copied into an AI tool.

The open-source core builds trust and lowers adoption friction. The commercial opportunity is not to sell a raw redaction script; it is to sell convenience, review quality, OCR, batch workflows, policy configuration, deployment, and support.

Positioning:

> Protect sensitive documents before they reach AI.

Core promise:

> A practical local checkpoint before cloud AI—not a claim of perfect anonymization or compliance.

## 2. Problem

Individuals and small teams increasingly paste emails, contracts, invoices, resumes, medical notes, booking records, and internal documents into AI tools. They often need the AI's reasoning or writing help but do not need to expose every name, account number, address, credential, or internal identifier.

Current alternatives are weak for this audience:

- Manual copy/paste and find-and-replace is slow and easy to miss.
- Enterprise DLP products are expensive and complex.
- Cloud redaction services introduce another data processor.
- Generic AI privacy advice is not an executable workflow.
- Local scripts are powerful but inaccessible to non-technical users.

## 3. Target customers

### First customers

1. AI consultants who need a safe document-preparation step for clients.
2. Freelancers and agencies handling client briefs, invoices, contracts, and exports.
3. Accountants, bookkeepers, and legal-adjacent professionals working with sensitive PDFs.
4. Small businesses adopting ChatGPT or Claude without an internal security team.
5. Local-AI and self-hosting communities that value inspectable tools.

### Later customers

- Healthcare and wellness practices, subject to appropriate legal review.
- HR and recruiting teams handling resumes and employee documents.
- Property managers and hospitality businesses handling guest records.
- Larger organizations requiring private deployment and configured policies.

Avoid claiming HIPAA, GDPR, SOC 2, or other compliance until the product, processes, contracts, and legal review genuinely support those claims.

## 4. Product ladder

### Priva Core — free/open source

Available now:

- Python CLI.
- PDF and text extraction.
- Deterministic rules for common secrets and identifiers.
- Optional local GLiNER model.
- Standard input and interactive paste workflow.
- JSON review manifest.

Purpose: trust, adoption, feedback, and a developer funnel.

### Priva Pro — paid desktop product

Build next:

- Signed macOS and Windows applications.
- Drag-and-drop files and folders.
- Review screen with accept/reject per detection.
- OCR for scanned PDFs.
- Batch processing.
- Custom rules and allowlists.
- Copy cleaned text and export to Markdown, TXT, DOCX, or PDF.
- Clear local-only mode and model download status.
- Automatic cleanup of temporary files.

Suggested initial price hypothesis: €39–€79 one-time for an individual license, with paid major-version upgrades.

### Priva Teams — business product

Build after Pro validation:

- Private/on-premise deployment.
- Team policy files and custom detection rules.
- Centralized configuration without centralizing document content.
- Admin documentation and support.
- Audit events that avoid retaining source text.
- Deployment assistance.

Suggested price hypothesis: €99–€299/month for a small team, plus €500–€2,000 for setup/customization. These are hypotheses to test, not final prices.

### Priva Secure AI Setup — service

Sell before the desktop app is complete:

- Local installation and configuration.
- AI document workflow audit.
- Custom PII/secret patterns.
- Staff training.
- Private local model setup.
- Written operating procedure and review checklist.

Suggested starting service range: €500–€2,000 depending on scope.

## 5. Differentiation

Priva should compete on trust and workflow, not on claiming the highest detection score.

- Local-first processing.
- Open-source inspectable core.
- No account required for the core.
- Practical copy/paste workflow for ordinary AI users.
- Human review built into the product language.
- Optional model layer instead of mandatory cloud inference.
- Deployable for clients who do not want document custody outsourced.

## 6. Go-to-market

### Phase 1 — validate the problem (weeks 1–2)

- Publish the landing page and GitHub repository.
- Create a short demo showing a raw invoice/email becoming reviewable scrubbed text.
- Ask 10 AI consultants, freelancers, and small businesses how they currently handle sensitive documents.
- Record the exact document types and missed detections they care about.
- Do not spend on ads yet.

Success signal: at least five people say they would install or pay for a better workflow, not merely star the repository.

### Phase 2 — sell the service first (weeks 3–6)

- Offer a fixed-price “local AI privacy setup.”
- Use Priva Core as the implementation foundation.
- Collect anonymized feedback on false positives, OCR, and workflow friction.
- Ask permission for testimonials; never use customer documents in marketing.
- Convert repeated custom requests into Pro features.

Success signal: first paid installation or a written commitment from a qualified prospect.

### Phase 3 — build Priva Pro (weeks 6–12)

Prioritize:

1. Review UI.
2. OCR.
3. Batch processing.
4. Custom rules.
5. Signed installer.
6. Export/copy workflow.
7. Detection benchmark with synthetic fixtures.

Do not build a multi-tenant cloud document-processing service unless customers explicitly demand it. It weakens the strongest local-first positioning and increases liability.

## 7. Marketing messages

Primary:

> Keep the document local. Send the AI only what it needs.

Secondary:

> A privacy checkpoint before ChatGPT, Claude, Gemini, and other cloud AI tools.

Trust message:

> Open-source core. Local processing. Human review required.

Avoid:

- “100% private.”
- “Guaranteed anonymization.”
- “GDPR compliant” without legal and technical substantiation.
- “Detects every secret.”
- Fear-based claims that imply customers are already in breach.

## 8. Distribution channels

Start with:

- GitHub and GitHub Discussions.
- Hacker News Show HN, when the product has a polished demo.
- Reddit communities focused on local AI, privacy, freelancers, and small business automation.
- Direct outreach to AI consultants and local IT providers.
- Short screen recordings showing the workflow.
- Partnerships with consultants who already install local AI tools.

Content topics:

- “What to remove before pasting a client PDF into AI.”
- “Local redaction versus cloud privacy APIs.”
- “Why redaction tools must show their uncertainty.”
- “A practical privacy workflow for small businesses using ChatGPT.”

## 9. Illustrative economics

These are planning scenarios, not forecasts. Assuming a digital sales platform/payment stack retains roughly 10%:

| Offer | Volume | Gross | Illustrative net |
| --- | ---: | ---: | ---: |
| €19 starter product | 10 sales | €190 | €171 |
| €49 Pro early access | 10 sales | €490 | €441 |
| €149 business package | 5 sales | €745 | €670.50 |
| €299 setup bundle | 2 sales | €598 | €538.20 |

The service model has the shortest path to revenue because one customer can justify more work than dozens of low-priced downloads. The open-source core should be treated as a lead generator for Pro and services.

## 10. Main risks and controls

| Risk | Control |
| --- | --- |
| False negatives | Conservative messaging, human review, synthetic benchmark, multiple detection layers |
| False positives | Confidence threshold, review UI, allowlists, user feedback loop |
| Sensitive files retained accidentally | No source values in manifests, overwrite protection, cleanup, clear documentation |
| Model/license changes | Pin and review dependencies/model terms before releases |
| Legal/compliance overclaiming | No compliance claims without legal review and evidence |
| Low willingness to pay | Sell setup/customization first and interview users before building a large app |
| Trust damage from a public leak | Never use real customer documents in tests, demos, screenshots, or support tickets |
| Brand/domain conflict | Complete trademark and registrar checks before paid launch |

## 11. First 90-day targets

- 1 public landing page.
- 1 clear 90-second product demo.
- 25 problem interviews or qualified conversations.
- 10 active Priva Core users outside the creator's own machine.
- 3 documented workflow case studies using synthetic or explicitly approved data.
- 1 paid setup customer.
- 1 small Pro waitlist with at least 20 qualified signups.
- A benchmark covering email, phone, addresses, IBANs, credentials, multilingual text, OCR output, and false positives.

## 12. Domain decision

`priva.ai` is already registered and live. `priva.app`, `priva.dev`, and `priva.tools` also show existing live DNS/HTTP services. WHOIS returned `No match` for `getpriva.com`, `usepriva.com`, and `priva-local.com` at the time of the check, but this is not a purchase guarantee; confirm availability at a registrar immediately before buying.

Recommended order to investigate:

1. `getpriva.com` — clearest commercial fallback.
2. `usepriva.com` — strong call-to-action and easy to say.
3. `priva-local.com` — accurately communicates the differentiator, but less elegant.
4. A distinctive country-code or new-TLD option after trademark review.

Do not register a domain, file a trademark, or commit to a paid brand campaign until the name is checked in the intended markets.

## 13. Immediate next actions

1. Share the landing page with 10 people who already use AI with business documents.
2. Ask what they would pay to avoid manually cleaning one real document.
3. Offer the first three Priva Secure AI Setup engagements manually.
4. Turn repeated requests into the Priva Pro backlog.
5. Verify domains and trademark conflicts before registration.
6. Keep the core open source and publish a transparent limitations page.
