# Interview pack

Section-wise Apache Camel interview questions and answers, with **YAML DSL** and **Java DSL** examples.

Open the PDF: [Camel-Interview-QA.pdf](Camel-Interview-QA.pdf).

Markdown source: [INTERVIEW.md](INTERVIEW.md).

Sections follow the [training library](../training/README.md): introduction, setup, core, DSL, EIPs, transformation, components, errors, advanced, testing, deployment, monitoring, and the four projects.

The shorter POC revision index stays in [docs/interview-questions.md](../interview-questions.md).

## Rebuild the PDF

From this folder, with Python 3 and Microsoft Edge or Google Chrome:

```powershell
python build_interview_pdf.py
```

The script writes `Camel-Interview-QA.pdf` here. Generated HTML stays in `_build/` and is not part of the published tree.
