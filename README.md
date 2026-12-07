# ShiftCheck

[Try ShiftCheck](https://shiftcheck-one.vercel.app/) · Load the high-load example and run a check. Change torque alone and compare the inspection result with the original reading.

An independent maintenance alert evaluation app. Move the score threshold to compare failures caught, failures missed and false alarms. Inspect the individual readings behind each count.

[![ShiftCheck machine condition check](https://github.com/user-attachments/assets/4ca90ad5-76e3-4c9e-8aff-e84653069d53)](https://shiftcheck-one.vercel.app/)

## Run locally

From the repository root, using Python 3.11 or 3.12, run:

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Data and evaluation

Uses the existing copy of S. Matzka’s [AI4I 2020 Predictive Maintenance Dataset](https://doi.org/10.24432/C5HS5C), a synthetic benchmark. The random forest uses process measurements, product type and derived load features. Identifiers and the five failure-mode labels are excluded from the inputs. Training and evaluation use disjoint contiguous record-ID blocks. These identifiers do not establish elapsed time. Evaluation measures current failure classification, with no validated lead time or remaining-life estimate.

Dataset license: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Vercel dashboard

The static dashboard in `public/` uses the same held-out readings and scores as the Python app. Run `python export_web.py` after updating the dataset or model, then commit the regenerated snapshot. Run `python -m http.server 8000 --directory public` for local preview. Vercel serves the committed files directly.

The Vercel home page checks one user-entered machine reading with an explainable decision tree. Run `python export_inspection.py` to regenerate its rule set, example readings and evaluation counts. The separate `/evaluation.html` dashboard retains the original random forest threshold experiment. Both models use the same ordered training and evaluation blocks.
