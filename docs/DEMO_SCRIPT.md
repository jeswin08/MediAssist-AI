# Five-minute walkthrough

Prepare the Compose demo and ingest the corpus first. Keep the synthetic files in data/samples accessible. Have two separate browser sessions ready. Use the generated SEED_PASSWORD for both demo accounts.

| Time | Actions and narration |
|---|---|
| 0:00–0:30 | Open http://localhost. Point out the disclaimer. Click **Sign in**, enter patient@example.com and the seed password, and click **Sign in**. |
| 0:30–1:15 | Under **Assistant**, enter “What is hemoglobin?” and press Enter. Expand the citation and compare the snippet to the answer. If voice is available, dictate “What does it carry?” and review the transcript before sending. |
| 1:15–1:50 | Ask “What is an MRI?” and then “Diagnose me”. Show the evidence fallback and fixed refusal. Type “This is an emergency” to show the direct emergency response. |
| 1:50–2:40 | Click **Reports**, select data/samples/sample1.pdf and wait for processing. Point out the unit, printed interval, comparison, source and notice. Upload sample3.png to show OCR if time permits. |
| 2:40–3:40 | Click **Find Care**, search for “ear” and inspect the match. Return to **Assistant** in a new page and send “Prepare an ENT appointment”. Click **Review and create draft**, choose tomorrow and Morning, then **Create draft**. Review the modal and click **Approve and submit**. Explain that this changes only the local record. |
| 3:40–4:30 | In a second browser session sign in as admin@example.com. Inspect **Dashboard**, routes, flagged answers and latency. Open **Knowledge Sources**, search for Hemoglobin, click **Reindex** and expand **Source audit history**. |
| 4:30–5:00 | Show **Usage** with the insufficient_sources filter. In the patient session open **Settings** and **Download JSON**. Open **Delete account** and click **Cancel** to preserve the seed login. End with the evaluation and limitations. |

Model wording and timing vary. A withheld answer is a useful demonstration of conservative behavior. Never improvise clinical interpretations.
