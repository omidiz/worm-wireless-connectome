# Literature review: novelty check (Phase 1)

Date: 2026-12-09. Question under review: does the neuropeptide ("wireless")
connectome improve prediction of measured signal propagation in *C. elegans*
beyond the wired (chemical + gap junction) connectome?

## How each entry was read

Every DOI below was resolved via doi.org on 2026-12-09 and redirected to the
right landing page. bioRxiv, APS and OUP landing pages returned HTTP 403 to
our client after the redirect, which only means they block bots. Content was
then read from:

- **[FT]**: full text (PMC XML via NCBI E-utilities, or the arXiv/Research
  Square PDF). The sections relevant to our question were read and searched.
- **[ABS]**: abstract only (OpenAlex or PubMed). Claims about these papers
  are limited to what the abstract says.
- **[preprint, unreviewed]**: not peer-reviewed (bioRxiv, arXiv, Research
  Square, OSF) as of 2026-12-09.

## Search log

| Source | What was done | Result |
|---|---|---|
| OpenAlex citation graph | All works citing Randi 2023 (W4388126567), Ripoll-Sánchez 2023 (W4388424601) and its preprint (W7111957106). Reproduce with `python scripts/lit_citing_works.py` (writes results/lit/citing_works.csv) | 189 + 184 + 21 = **320 unique** citing works; **111** flagged by keywords (modelling AND extrasynaptic/propagation terms); all 320 titles screened by hand |
| OpenAlex keyword search | 6 queries combining *elegans* with neuropeptide/extrasynaptic/monoamine/multilayer/wireless + model/simulation/predict/optogenetic (2015-2026, top 15 each) | no new relevant work beyond the citation graph except Bentley 2016 (below) |
| Europe PMC (PubMed + preprints) | 3 full-text queries (103, 49 and 3,271 hits; top 40 screened each) + 1 preprint-only (SRC:PPR) query (18 hits) | no new relevant work |
| PubMed (E-utilities) | abstracts for Cook 2019, Witvliet 2021, Venkatesh 2025, Currier 2025, Beirán 2025 | used below |
| arXiv API | 2 queries: *elegans* AND (neuropeptide OR extrasynaptic OR neuromodulation OR wireless); *elegans* AND connectome AND (optogenetic OR perturbation OR propagation) | 8 + 14 records; relevant ones already found |
| Lab check | OpenAlex author records, works 2023-2026 matching "elegans": Leifer (A5005054859, 20), Schafer (A5050316172, 20), Beets (A5070285020, 30), Zimmer (A5003906871, 11); titles screened | see "Lab check" |

**Not searched / blocked:**
- Google Scholar: `scholar.google.com` returned HTTP 403 (blocks automated
  access).
- bioRxiv website: `www.biorxiv.org` returned 403, so bioRxiv full texts
  could not be read. bioRxiv records were reached through OpenAlex and
  Europe PMC metadata instead.
- Semantic Scholar API: 429 (rate-limited).
- Europe PMC: intermittent timeouts and 503 errors.

**Limits:** works that neither cite the two anchor papers nor match our
keywords could be missed. Theses and conference abstracts were not covered
systematically.

---

## A. Core data papers

### A1. Randi, Sharma, Dvali & Leifer (2023). Neural signal propagation atlas of *Caenorhabditis elegans*. Nature 623:406-414. [FT]
- Link: https://doi.org/10.1038/s41586-023-06683-4 (PMC10632145). Preprint:
  https://doi.org/10.48550/arXiv.2208.04790 [preprint version].
- **What they did:** two-photon optogenetic stimulation of single neurons
  with simultaneous whole-brain calcium imaging. Signal propagation was
  measured in 23,433 neuron pairs across the head. Stimulation every 30 s,
  responses analysed in a 30 s window. Also measured in *unc-31* mutants,
  which are defective in dense-core-vesicle (DCV) release (18 animals).
- **Main results:**
  - A connectome-constrained biophysical model with anatomical weights and
    polarities predicted the measured response amplitudes poorly: R² < 0
    (Fig. 3d).
  - Fitting the weights and signs while forbidding new connections improved
    agreement, but it "remained poor".
  - *unc-31* data agreed better with anatomy than wild-type data.
  - A screen found **53 candidate purely extrasynaptic pairs** (functionally
    connected in WT at q < 0.05, non-connected in *unc-31* at q_eq < 0.05).
    Most express peptide/receptor combinations consistent with peptidergic
    signalling (Supplementary Table 1, built from CeNGEN + Beets 2023
    following Ripoll-Sánchez 2022). Example: M3L→URYVL via FLP-4→NPR-4 and
    FLP-5→NPR-11. Some act on sub-second timescales.
  - The measured kernels predict spontaneous correlations better than
    anatomy does (Fig. 6).
- **Data:** OSF 10.17605/OSF.IO/E2SYT; browsable at funconn.princeton.edu.
  Dvali 2025 cites DANDI 001075. Neither link opened yet; to verify in
  Phase 2.
- **Overlap with our question:** high. This paper shows experimentally that
  DCV-dependent signalling contributes. It does **not** add a
  neuropeptide-connectome layer to a model or quantify the predictive gain
  from one.

### A2. Ripoll-Sánchez, Watteyne, ..., Beets, Vértes & Schafer (2023). The neuropeptidergic connectome of *C. elegans*. Neuron 111:3570-3589. [FT]
- Link: https://doi.org/10.1016/j.neuron.2023.09.043 (PMC7615469). Preprint:
  https://doi.org/10.1101/2022.10.30.514396 [preprint version].
- **What they did:** combined CeNGEN single-cell expression, EM anatomy and
  peptide-GPCR pharmacology (Beets 2023; EC50 ≤ 500 nM gave 92
  peptide-receptor couples). Edges were built under four diffusion models
  (long-range, mid-range, short-range, contact).
- **Main results:**
  - The network is dense: 0.3437 (short-range) and 0.4429 (mid-range),
    versus 0.0251 for synapses and 0.0236 for monoamines.
  - Overlap with synapses is modest: 1,522 pairs have both.
  - The rich club is 156 neurons (166 for mid-range).
  - The paper is purely structural: no dynamics and no comparison with
    activity data.
- **Overlap:** this is our input layer. Its high density is a key design
  constraint (see Verdict).

### A3. Cook et al. (2019). Whole-animal connectomes of both *C. elegans* sexes. Nature 571:63-71. [ABS]
- Link: https://doi.org/10.1038/s41586-019-1352-7. "Quantitative
  connectivity matrices that encompass all connections from sensory input to
  end-organ output" for both adult sexes (abstract). Candidate wired layer.

### A4. Witvliet et al. (2021). Connectomes across development reveal principles of brain maturation. Nature 596:257-261. [ABS]
- Link: https://doi.org/10.1038/s41586-021-03778-8. Connectomes across
  development (OpenAlex/PubMed record; abstract text not returned, so
  details to be read in Phase 2). Randi 2023 averaged three adult
  connectomes and an L4 connectome for its anatomical model weights [FT of
  A1].

### A5. Beets et al. (2023). System-wide mapping of peptide-GPCR interactions in *C. elegans*. Cell Reports 42:113058. [ABS]
- Link: https://doi.org/10.1016/j.celrep.2023.113058. Reverse-pharmacology
  screen of 55,384 possible interactions, giving 461 cognate peptide-GPCR
  couples. Source of the EC50 values behind A2 and Randi's Supplementary
  Table 1.

### A6. Bentley et al. (2016). The multilayer connectome of *C. elegans*. PLoS Comput Biol 12:e1005283. [ABS]
- Link: https://doi.org/10.1371/journal.pcbi.1005283.
- **What they did / found:** mapped putative monoamine connections and a
  subset of neuropeptide connections, forming a multiplex with synaptic and
  gap-junction layers. Low overlap between wired
  and wireless layers, and significant multilink motifs.
- **Overlap:** structural only, no dynamics. A precursor of A2 and source of
  the monoamine layer.

---

## B. Predicting the Randi atlas from the connectome (topic a)

### B1. Creamer, Leifer & Pillow (2024/2025). Bridging the gap between the connectome and whole-brain activity in *C. elegans*. bioRxiv. [FT] **[preprint, unreviewed]**
- Link: https://doi.org/10.1101/2024.09.22.614271 (full text via PMC12485687,
  the PMC copy of the bioRxiv preprint). An OSF version also exists
  (osf.io/qxhjd, not opened). Code: github.com/Nondairy-Creamer/Creamer_LDS_2024
  (not opened yet).
- **What they did:**
  - Fit a latent linear dynamical system (Kalman filter-smoother) to the
    Randi WT recordings: 110 animals, 156 head neurons, 80 animals for
    training and 30 held out.
  - Weights are non-zero only where a chemical or electrical synapse exists
    (9.4% of pairs).
  - Evaluated on in-silico stimulus-triggered averages (STAM = area under
    the 30 s response).
- **Main results:**
  - Model-vs-data STAM correlation 0.15. The data's own train-test
    correlation is 0.16, so the relative correlation is **0.92**.
  - A shuffled-connectome model performed much worse, across several
    shuffles.
  - **A fully-connected model (all pairs, about 10x more weights) did not
    improve STAM prediction overall.** It did improve on Randi's **56**
    purely extrasynaptic pairs (p = 0.011, two-sided paired correlation
    test).
  - The fully-connected model captured correlation structure slightly
    better.
  - Removing multi-hop propagation hurt performance.
  - On synthetic data with strong extrasynaptic signalling, the
    connectome-constrained model does fail. This shows the test can detect
    such signalling.
- **Not done:**
  - The extracted text never uses the neuropeptide connectome as a
    constraint or prior. "Beyond the connectome" means all-to-all only.
  - No *unc-31* analysis appears in the text.
  - The authors call the model linear and time-invariant, unable to
    represent neuromodulation. They note that animal-to-animal variability
    may mask extrasynaptic effects.
- **Overlap:** very high. This is the closest prior work and the baseline we
  must reproduce. It gives a provisional negative answer to the naive form
  of our question, using an unstructured extra-edge set.

### B2. Sale & Richardson (2026). Connectome structure constrains neural activity across scales. bioRxiv. [ABS] **[preprint, unreviewed]**
- Link: https://doi.org/10.64898/2026.11.03.762695.
- **What they found (abstract):**
  - Direct synaptic connectivity poorly predicts whether stimulating one
    neuron evokes a response in another.
  - A parameter-free path-based predictor does substantially better. Most of
    the information is carried by two-step paths.
  - Coarse-graining to cell classes preserves the prediction.
- **Not covered:** the abstract does not mention extrasynaptic layers. The
  full text could not be read (bioRxiv blocked, Europe PMC 503).
- **Overlap:** medium. A wired-only, parameter-free baseline we should
  include.

### B3. Lee (2026). What an atlas-fitted connectome can and cannot do: evolutionary search over interneuron stimulation in a whole-body *C. elegans* model. bioRxiv. [ABS] **[preprint, unreviewed]**
- Link: https://doi.org/10.64898/2026.09.06.749731.
- **What they did / found:**
  - OpenWorm c302 network with dynamics fitted once to the atlas, used in a
    body/behaviour simulation.
  - In the fitted network the sensory-to-command step is "silent".
  - Shuffling the wiring cut performance to a fifth. That loss was carried
    by the gap-junction layer.
- **Overlap:** low-medium. Wired-only, and behaviour-focused.

### B4. Dvali, Seguin, Betzel & Leifer (2025). Diverging network architecture of the *C. elegans* connectome and signaling network. PRX Life. [FT]
- Link: https://doi.org/10.1103/6wgv-b9m6 (PMC11702810; arXiv 2412.14498).
- **What they found:**
  - Modules of the signal-propagation network do not align with anatomical
    modules; the pharynx is the exception.
  - The signalling rich club differs from the anatomical one. Only AVEL/R
    belong to both.
  - Extrasynaptic signalling is discussed only as a possible cause. No
    peptide layer is analysed.
- **Overlap:** low-medium. Structure-function comparison, no prediction.

### B5. Kinger, Bertram, Dyballa, Yemini & Zucker (2026). Inferring active neural circuits using diffusion scores. arXiv. [FT] **[preprint, unreviewed]**
- Link: https://doi.org/10.48550/arXiv.2605.02852.
- **What they did:** inferred lag-specific directed edges from whole-brain
  calcium-imaging activity ("under varying stimuli"; no stimulation of
  single neurons), then benchmarked them against the Cook connectome, the
  Randi atlas and a monoamine connectome.
- **Main result:** lag profiles were "consistent with known receptor
  kinetics".
- **Overlap:** low. The atlas is used as a benchmark for inference from
  spontaneous activity, not predicted from structure.

### B6. Moutuou & Benali (2026). Sensory recurrence and convergent integration in the *C. elegans* connectome. bioRxiv. [ABS] **[preprint, unreviewed]**
- Link: https://doi.org/10.64898/2026.10.29.762790.
- **What they found:** a KMS-based "feedback coefficient" on the synaptic
  wiring locates recurrence in sensory neurons. It is motivated by the
  atlas's non-feed-forward flow, but the abstract reports no quantitative
  atlas prediction.
- **Overlap:** low.

### B7. Simeon, Kashyap, Kording & Boyden (2024). Homogenized *C. elegans* neural activity and connectivity data. arXiv. [ABS] **[preprint, unreviewed]**
- Link: https://doi.org/10.48550/arXiv.2411.12091.
- **What it is:** a data resource (HuggingFace) with 12 activity datasets
  and 9 connectome annotations, including "1 signal propagation study".
- **Overlap:** none for the question. Possibly useful for data loading.

---

## C. Synaptic + neuropeptide/monoamine layers in one model of *C. elegans* (topic b)

### C1. Moutuou & Benali (2025). Brain functions emerge as thermal equilibrium states of the connectome. Physical Review Research. [ABS]
- Link: https://doi.org/10.1103/jmqh-bqnc (arXiv 2408.14221).
- **What they did:** an algebraic-quantum (KMS-state) model built on the
  anatomical *and* extrasynaptic connectomes, which defines a "functional
  connectome" and an integration index.
- **Not covered:** the abstract reports no comparison with measured activity
  or the atlas. Full text not read.
- **Overlap:** medium in input, low in test. Theoretical, not validated
  against data as far as the abstract shows.

### C2. Sunil, Benali & Moutuou (2026). Thermodynamic connectivity reveals functional specialization and multiplex organization of extrasynaptic signaling. arXiv. [FT] **[preprint, unreviewed]**
- Link: https://doi.org/10.48550/arXiv.2604.02057.
- **What they did:** derived functional connectivity from the synaptic
  connectome (KMS equilibrium) and compared it with the neuropeptidergic
  connectome.
- **Main result:** four "communication regimes".
- **Not covered:** in the text we extracted, Randi 2023 appears only in the
  reference list. We found no test against the measured atlas.
- **Overlap:** medium. Same inputs, but structure-vs-structure, no
  prediction of measurements.

### C3. Reyner-Fuentes, Rudolph, Peláez-Moreno & Valverde-Albacete (2026). Every route counts, but some count more: a max-plus view of the *C. elegans* brain. arXiv. [FT] **[preprint, unreviewed]**
- Link: https://doi.org/10.48550/arXiv.2610.37587.
- **What they did:** propose that the functional connectome emerges from a
  composite of electrical, synaptic, monoaminergic, neuropeptidergic and
  hormonal layers (max-plus algebra).
- **Not done:** they state that the layers "cannot yet be combined into this
  composite operator". The five networks, including the atlas, are analysed
  separately for dominant feedback loops. The atlas is treated as "an
  experimental observation of the composite operator", not predicted.
- **Overlap:** medium conceptually. It proposes our combination but does not
  test it.

### C4. Li (2026). A physiology-anchored, full-channel whole-worm platform: building *C. elegans* in silico, block by block, from measured constants. Research Square. [FT] **[preprint, unreviewed]**
- Link: https://doi.org/10.21203/rs.3.rs-11389227/v2.
- **What they did:** a conductance-based whole-animal model with no trained
  parameters. Only 2 peptide systems are implemented (NLP-12/CKR-2,
  FLP-14/FRPR-19). The author declares about 90 neuropeptide systems and
  the monoamine layer missing.
- **Main result:** points to RIPL→AIML as the strongest extrasynaptic edge
  in the Randi atlas. Its marker peptides (NLP-51, NLP-73) have no known
  receptor, which gives a ligand-receptor prediction.
- **Overlap:** low-medium. No systematic atlas prediction, and peptides are
  mostly absent.

### C5. Ortega de Farias & Valverde Albacete (2025). Dynamic modeling of *C. elegans* locomotion: integrating synaptic, electrical, and peptidergic pathways. Fundación Avanza (DACIU) report. [FT] **[not peer-reviewed; student-programme report]**
- Link: https://doi.org/10.60096/fundacionavanza/4002025.
- **What they did:** a functional locomotion model. It uses the Randi atlas
  to *assign* directional weights, so the atlas is an input, not a test.
- **Overlap:** low.

### C6. Moza & Zhang (2025). CeDNe: a multi-scale computational framework for modeling structure-function relationships in the *C. elegans* nervous system. bioRxiv. [ABS] **[preprint, unreviewed]**
- Link: https://doi.org/10.1101/2025.11.03.683805.
- **What it is:** a software framework combining anatomy, the
  neuropeptide-receptor distribution and imaging data, with simulation and
  optimisation tools.
- **Not covered:** the abstract reports no result on peptide contribution to
  atlas prediction.
- **Overlap:** tool, possibly useful.

### C7. Vickneswaran, Ponzi, Sinha, Cohen, Larson & Gleeson (2026). The *C. elegans* Connectome Toolbox. bioRxiv. [ABS] **[preprint, unreviewed]**
- Link: https://doi.org/10.64898/2026.11.04.764366.
- **What it is:** a curated multimodal connectivity library, including
  monoaminergic, neuropeptidergic and functional connectivity data (Python
  library + openworm.org/ConnectomeToolbox).
- **Overlap:** a data-access candidate for Phase 2. No result on our
  question.

### C8. Zhao et al. (2024). An integrative data-driven model simulating *C. elegans* brain, body and environment interactions (BAAIWorm). Nature Computational Science. [ABS]
- Link: https://doi.org/10.1038/s43588-024-00738-w.
- **What it is:** a multicompartment brain model with a body model. The
  abstract does not mention extrasynaptic or peptide signalling.
- **Overlap:** low.

---

## D. Papers citing Ripoll-Sánchez or Randi that model extrasynaptic signalling (topic c)

These overlap with B and C. Papers that model extrasynaptic signalling in some
form:

- **B1 (Creamer 2024):** an all-to-all proxy for extrasynaptic connections.
- **B5 (Kinger 2026):** neuromodulatory lag profiles.
- **C1 and C2 (Moutuou 2025; Sunil 2026):** KMS on extrasynaptic layers.
- **C3 (Reyner-Fuentes 2026):** max-plus multilayer.
- **C4 (Li 2026):** 2 peptide systems implemented.
- **Outside *C. elegans*:** Bray et al. (2024), Cell Reports,
  https://doi.org/10.1016/j.celrep.2024.114580 [ABS]. Planarian; neural
  network modelling shows that long-range peptidergic signals restore coarse
  behaviour after injury. Low overlap.

Of the 320 citing works, none of those screened uses the neuropeptide
connectome as a structural constraint in a dynamical model evaluated on
held-out atlas data.

## E. Lab check

- **Leifer lab:** Randi 2023 (A1), Creamer 2024 (B1), Dvali 2025 (B4) and
  Sharma et al. 2024, "TWISP: a transgenic worm for interrogating signal
  propagation" (Genetics; screened by title only, not cited for content).
  No Leifer-lab work adds a peptide-connectome layer to an atlas model.
- **Schafer and Beets labs:**
  - Ripoll-Sánchez 2023 (A2) and Beets 2023 (A5).
  - Reviews: Watteyne et al. 2024, Genetics,
    https://doi.org/10.1093/genetics/iyae141 [ABS]; Venkatesh et al. 2025,
    J Biosci, https://doi.org/10.1007/s12038-025-00513-7 [ABS]; Beets &
    Watteyne 2025, Curr Opin Neurobiol,
    https://doi.org/10.1016/j.conb.2025.103027 [ABS].
  - Structural metrics and deorphanisation work.
  - The review abstracts do not report atlas modelling. Full texts not read.
- **Zimmer lab:** among 11 records (2023-2026), the titles show no work on
  atlas prediction or peptide-layer models. None are cited here, since they
  were screened by title only.
- **Multi-lab white paper:** Haspel et al. (2023), arXiv,
  https://doi.org/10.48550/arXiv.2308.06578 [ABS] **[preprint, unreviewed]**.
  Co-authors include Beets and Zimmer (per the OpenAlex author records). Argues for whole-nervous-system
  input-output models built from perturbation data. Position paper.

## F. Methods context (other systems / general)

- **Beirán & Litwin-Kumar (2025).** Prediction of neural activity in
  connectome-constrained recurrent networks. Nat Neurosci.
  https://doi.org/10.1038/s41593-025-02080-4 [FT, partially read].
  - General theory of when connectome-constrained models predict activity.
  - Warns that systems "largely driven by unmodeled processes such as the
    effects of neuropeptides or gap junction couplings" may have too much
    model mismatch.
- **Currier & Clandinin (2025).** Infrequent strong connections constrain
  connectomic predictions of neuronal function. Cell.
  https://doi.org/10.1016/j.cell.2025.05.007 [ABS].
  - Fly visual system; connectome predictions were good for some response
    properties and poor for others.
  - Strong inputs have a disproportionate influence.
- **Seguin, Puxeddu, Faskowitz, Betzel & Sporns (2025).** Connectome
  architecture favours within-module diffusion and between-module routing.
  bioRxiv. https://doi.org/10.1101/2025.02.10.637586 [ABS]
  **[preprint, unreviewed]**.
  - Diffusion vs. routing communication models.
  - Candidate parameter-free baselines.

---

## Verdict

### Already done
1. **Anatomy-parameterised wired models predict the atlas poorly.** R² < 0
   with anatomical weights; still poor with fitted weights. Experimental
   evidence (*unc-31*) shows DCV-dependent extrasynaptic signalling
   contributes, including 53 candidate purely extrasynaptic pairs
   (Randi 2023, A1).
2. **A wired-connectome-constrained linear dynamical model fitted to
   activity reaches 0.92 of the data's own reliability** on held-out
   animals. A shuffled connectome does much worse. **An all-to-all
   extension does not help on average but helps on the 56 extrasynaptic
   pairs (p = 0.011)** (Creamer 2024, B1, preprint).
3. **Parameter-free path-based predictors** on the wired connectome
   beat direct connectivity (Sale 2026, B2, preprint).
4. **Joint structural / theoretical analyses** of wired + wireless layers
   exist (A6, C1, C2, C3). None of those we read tests prediction of
   measured propagation.

### Still open (no work found)
- Using the **neuropeptide connectome itself (A2)**, rather than
  unstructured all-to-all edges, as the extra layer or prior in a dynamical
  model, evaluated on **held-out atlas data** against wired-only and
  **matched null networks**.
- **Ablating individual peptide-receptor couples** in such a model.
- Using the ***unc-31* atlas as a genetic control** for a model-based
  peptide effect.
- Testing which of Ripoll-Sánchez's **diffusion-range models** (contact /
  short / mid / long) best explains measured propagation.

### Consequences for our design
- The naive version, "does adding the peptide layer improve overall
  prediction?", is **probably answered as roughly null** by Creamer 2024.
  - The aggregate peptide network has density 0.34-0.44, close to the
    all-to-all model they tested.
  - The STAM noise ceiling is low: train-test correlation 0.16.
- Any gain will be small and concentrated in a few pairs. We need:
  - noise-ceiling-normalised metrics;
  - held-out animals;
  - subset-specific endpoints;
  - density-matched nulls.

### Sharpened questions that still look novel
1. **Specificity of the peptide prior.** In a connectome-constrained model
   of the atlas (reproducing Creamer 2024), does adding non-synaptic weights
   *only on neuropeptide-connectome edges* improve held-out prediction more
   than:
   - (i) wired-only;
   - (ii) all-to-all;
   - (iii) density-matched random extra edges;
   - (iv) degree-preserving shuffles of the peptide network?

   Primary endpoint: pairs without short wired paths and Randi's
   extrasynaptic candidates.
2. **Genetic double dissociation.** Is the model-based peptide gain present
   in wild-type atlas data and absent (or reduced) in *unc-31* data, which
   lack DCV release? This adds a biological control to the statistical
   nulls.
3. **Which couples and which diffusion range.**
   - Leave-one-couple-out (92 couples) and leave-one-range-model-out
     ablations, ranked against permutation nulls.
   - Do the informative couples match Randi's candidate pairs and low EC50?
   - Does the atlas favour short-range or mid-range diffusion? This would be
     a functional test of an assumption Ripoll-Sánchez could only set from
     expression.

### Risks
- Data from Creamer 2024 imply a low ceiling for predicting single-pair
  responses.
- A 30 s calcium window may miss slow neuromodulation.
- Some key comparators are preprints (B1, B2, C2, C3) and may change.
- Sale 2026 and Lee 2026 were read as abstracts only.
