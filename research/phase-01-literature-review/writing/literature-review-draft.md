# Literature Review Draft (DRAFT v0.1, 2026-11-18)

Every claim maps to an entry in ../literature-review-matrix.md. Items marked [abstract] were read at abstract/record level only.
No experimental results of this project are reported here.

## 1. Shortcut learning and non-clinical information in medical imaging
Medical imaging classifiers can exploit characteristics of the data that are unrelated to pathology. DeGrave et al. showed that chest-radiograph
COVID-19 models relied on confounders and failed at new hospitals [abstract], and also noted that external evaluation does not by itself show that a model
relies on pathology. Jabbour et al. described spurious class skew and recoverable attributes in chest X-rays [abstract]. Ong Ly et al. studied data-acquisition
bias across 13 datasets and several modalities and reported performance overestimated by up to 20% on average [abstract]. Yang et al. found that correcting
demographic shortcuts reduced generalisation to new populations [abstract]. In structural MRI, Tinauer et al. found that skull-stripping introduced contour
information that models used for Alzheimer's classification [abstract], which makes preprocessing itself a source of shortcuts.

## 2. Site information in Parkinson's disease MRI
Souza et al. reported that deep models trained on T1-weighted scans from 41 sites could classify the originating site with 85% accuracy, and that simple intensity
harmonisation did not remove the information [abstract]. In a PD classifier, linear probes on frozen features predicted site, scanner and sex above chance [abstract].
Vigneshwaran et al. applied counterfactual removal of the site attribute from learned representations in a nine-site cohort (835 subjects) and reported a fall in PD AUROC from
0.74 to 0.65 [abstract], distinguishing the presence of an attribute from its use. Unseen-site performance in this literature is fragile: weighted F1 0.36 on an unseen site
in an earlier study [abstract]; AUC 0.550 once batch-effect leakage was prevented in an eleven-scanner cohort [abstract]; and AUC 0.670 for site-held-out folds in early PD in a preprint [abstract].

## 3. Predictive uncertainty and its limits under shift
Ovadia et al. evaluated predictive uncertainty under dataset shift and reported that deep ensembles were the most robust of the methods compared and that models can become
confidently wrong as shift grows [abstract, authors' blog]. Systematic review evidence indicates that Monte-Carlo dropout and deep ensembles are the most frequently used
uncertainty methods in medical image classification (Kurz et al., 2022, covering 2016-2021). The interpretation of ensemble disagreement is itself contested: Wimmer et al.
argued in a workshop paper, using synthetic image tasks, that strong shortcuts make epistemic uncertainty manifest as disagreement among members, while noting that members
could converge on the same shortcut without disagreement [full text read].

## 4. Selective prediction and error detection under shift
Selective prediction has been evaluated in chest radiography [abstract], endoscopy under acquisition-resolution shift [abstract], brain-tumour MRI without external validation
[abstract] and thyroid ultrasound under external dataset shift [abstract; preprint]. In the last two sources the ensemble-disagreement score did not rank errors better than simpler
scores [thyroid preprint] and recalibration restored calibration but not discrimination [endoscopy]. Reporting practice varies: a recent brain-tumour study notes that coverage,
selective risk and rejection enrichment are rarely reported together.

## 5. Cross-site PD classification with ensembles and uncertainty
Ensemble learning has been proposed to stabilise cross-site PD classification, with high accuracy reported on an external PPMI set [Franklin Open, abstract; uncertainty not mentioned
in the abstract]. A multimodal AD/PD study applied Monte Carlo dropout with external PPMI and ADNI validation [abstract; error-ranking evaluation unknown]. A PD MRI ensemble with
calibration was evaluated on a public 150-patient slice dataset [abstract]. None of the retrieved sources evaluates error ranking or selective prediction for held-out sites in PD T1 MRI.

## 6. Synthesis
(i) Site information is present in PD T1 MRI and may be used; (ii) unseen-site PD classification is fragile and published headline accuracies are inconsistent with strict held-out-site
results; (iii) ensemble uncertainty and selective prediction are established elsewhere but not characterised under held-out-site shift in this task; (iv) the interpretation of
disagreement under shortcuts is theoretically motivated but untested in medical data. These four points define the problem addressed in Phase 2.

## Limitations of this review
Web-based, non-exhaustive search; single screener; abstract-level reading of most sources; four sources unresolved (see search-log.md).
