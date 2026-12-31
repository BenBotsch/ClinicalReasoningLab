# Experiments

## C1 Selection of questions

1. [Synthea](https://synthetichealth.github.io/synthea/) generates FHIR example data. [DDXPlus](https://arxiv.org/abs/2205.09148) is adapted separately for standardised questions and answers. The two codings are not equated automatically.
2. A deterministic simulator manages the state of the case. An optional language model varies the wording only and must not add facts.
3. A control group with a fixed order is compared with a decision tree, Bayesian information gain and a constrained language model. Contextual bandits, MCTS or POMDP follow later under an identical question budget.
4. The recall of the information marked as required is measured per case after 3, 5 and 10 questions. A required escalation ends the dialogue immediately. Leaving out mandatory questions is never rewarded.
5. Without independent expert annotation, the results are labelled as coverage of the simulator or schema. A rating by a model alone does not establish medical validity.

## C2 Comparable cases and hypotheses

Gower distance covers mixed structured data, Jaccard symptom sets, cosine text and dynamic time warping comparable time series. Contrastive learning with separated patients follows later. The similarity is

$$
S(i,j)=\frac{\sum_m w_m a_m s_m(i,j)}{\sum_m w_m a_m}
$$

where $a_m$ is one only if both cases are comparable for modality $m$. A minimum coverage is required, and a denominator of zero yields no hit. Differences and missing modalities are shown next to each hit. Similarity is not a probability of diagnosis.

The baselines are logistic regression, naive Bayes and CatBoost. A small general language model is then compared with [MedGemma](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card) or [MedGemma 1.5 4B](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card-v1.5). Suitability for German is checked separately.

## C3 Report draft

Mutations swap negation, side, period or unit, and the check has to find them. [ReXErr](https://arxiv.org/abs/2409.10829) serves as a template for controlled report errors.

| Metric | Contract |
|---|---|
| Required evidence recall@5 | Share of supported required information after five questions, averaged per case |
| Critical omission rate | Cases with at least one omitted critical piece of information among the cases annotated for it |
| Unsupported finding rate | Unsupported observation sentences divided by all claimed observation sentences |
| Top-3 recall | Correct simulation reference among three hypotheses, separate from report quality |
| Burden and coverage | Questions, repetitions, aborts, correct escalations and abstentions |

## Extensions

[PTB-XL](https://physionet.org/content/ptb-xl/) covers ECG with a signal baseline and a 1D CNN. [MedMNIST](https://medmnist.com/) covers small image tests, with MONAI, nnU-Net, Swin UNETR, MedSAM or MedSigLIP as later candidates. [GraSCCo](https://zenodo.org/records/11502329) provides German synthetic documents. [MIMIC-IV-Note](https://physionet.org/content/mimic-iv-note/) and MIMIC-CXR are separate research tracks with restricted access. No data, derivatives or prompts from them enter the public repository or external standard logging. The [guidance of PhysioNet](https://physionet.org/news/post/llm-responsible-use/) applies.

## Literature

[AMIE](https://www.nature.com/articles/s41586-025-08866-7) motivates the evaluation of dialogue. According to the guide, [KlinikeBench](https://arxiv.org/abs/2609.38480) describes 333 tasks written by experts with separate virtual patients and tools. [Beyond the Chief Complaint](https://arxiv.org/abs/2612.46587) deals with the selection of informative questions.
