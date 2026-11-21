# PPMI Data Governance and Publication Addendum, v0.1

Date: 2026-11-19. Status: PROPOSED. The content of this addendum has not been approved. It supplements Document 3 Part 2 sections 14 and 19, which are not revised.
Source: the PPMI Data Use Agreement and its Appendix A, as supplied by the investigator on 2026-11-19. This is a working reading in paraphrase, not legal advice. The text on the PPMI/LONI site governs.
Labels: [PROPOSED] not approved; [UNRESOLVED] open; DUA statements are marked as facts from the DUA text.

## 1. AI tools
DUA text: the agreement prohibits using AI tools on PPMI data where the tool offers no guarantee that inputs are contained; Appendix A states that applying AI agents to individual-level PPMI data is prohibited even where sharing is prevented. The agreement does not clearly address aggregate summaries.
[PROPOSED] P-1 No participant-level data, images or identifiers are entered into any AI tool.
[PROPOSED] P-2 No PPMI-derived outputs, including aggregate counts and performance metrics, are entered into any AI tool until PPMI confirms in writing that this is permitted.
[PROPOSED] P-3 Until then, AI assistance is limited to design, literature and code work on synthetic data. Cohort-audit outputs are interpreted locally against pre-specified rules.

## 2. Computational resources
DUA text: analytic methods and model training (including fine-tuning) must not run on third-party resources whose operators retain user content long term or use it to train public-facing models. An opt-out clause is not sufficient protection. For services such as Azure, Google Cloud, AWS and Runpod the investigator must review the terms of use to ensure the workflow is secure.
[UNRESOLVED] Whether Google Colab or Google Drive meets these criteria has not been reviewed.
[PROPOSED] P-4 No PPMI data on Colab, Drive or any third-party platform until its terms have been reviewed against these criteria and PPMI has confirmed in writing that the platform is acceptable.
[PROPOSED] P-5 Contingency options, none chosen, assessed only after PPMI replies: a different compliant compute resource; reduced-resolution or lighter models on local hardware (a scientific change requiring approval); a different compliant dataset (changes the study).

## 3. Model weights and derived outputs
DUA text: PPMI prohibits sharing participant-level data even if processed or lacking subject codes; a model trained on participant-level data may only be shared through MJFF-approved methods; derived participant-level data can be archived through PPMI on request.
[PROPOSED] P-6 Trained weights are not released publicly. Any sharing follows MJFF-approved methods.
[PROPOSED] P-7 Participant-level predictions and any derived participant-level data are never public.
[PROPOSED] P-8 Derived outputs are kept in a retrievable form, because PPMI may request submission of derived data.

## 4. Publication and intellectual property
DUA text: manuscripts are sent to the PPMI Data and Publications Committee for administrative review; the acknowledgement follows the Publications Policy; the data version is noted; abstracts, posters and other outputs go to the committee and to a public platform; analyses of PPMI data are to be made freely available through the PPMI website where journal terms allow.
[PROPOSED] P-9 Record the data-cut date, download date and data version for every analysis.
[PROPOSED] P-10 Confirm the current official study name and acknowledgement wording from the Publications Policy before any manuscript text is written. The DUA names the study the Parkinson's Precision Medicine Initiative, while earlier project documents use a different expansion.

## 5. Safeguards, institutional rules and ongoing obligations
DUA text: appropriate administrative, physical and technical safeguards are required; institutional and review-board rules apply where an institution is involved; accurate information on persons and planned analyses must be provided; annual update requests must be answered.
[PROPOSED] P-11 Full-disk encryption and restricted access for all PPMI files; no PPMI files outside encrypted storage.
[UNRESOLVED] Institutional affiliation is as a student; whether institutional research or ethics rules apply to this project is to be determined with the institution (gate G-C).
[PROPOSED] P-12 Keep the planned analyses described in the application consistent with the analyses actually run; report changes to PPMI when required.

## 6. Questions for the PPMI committee [PROPOSED]
(a) May aggregate, non-participant-level summaries be discussed with a hosted AI assistant used for study design? (b) Is Google Colab, or a paid cloud GPU instance under specified contractual terms, acceptable for training neural networks on de-identified PPMI MRI? (c) What is the process for sharing a trained model or aggregate results? (d) In what format should derived outputs be submitted if requested?

## 7. Open items
Written answers from PPMI to section 6; review of provider terms; institutional determination; confirmation of study name and acknowledgement wording.
