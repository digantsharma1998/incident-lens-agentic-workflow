# Final Upload Checklist

## Required submission items

- [x] Complete source code and agent instructions
- [x] Improvement changelog, including a removed experiment
- [x] Fair baseline using the same 12 evaluation cases
- [x] Primary metric and complete case-level results
- [x] Clean-environment reproduction guide
- [x] Representative trajectories for every agent
- [x] Five-minute solution video script
- [x] Synthetic data only; no company or customer information
- [x] Human approval before consequential action
- [x] Browser, Swagger, Postman, and CLI demonstrations

## Before uploading

- [ ] Create a public or judge-accessible GitHub repository
- [ ] Push the exact contents of this folder
- [ ] Run `python3 -m incident_lens.evaluate`
- [ ] Run `python3 -m unittest discover -s tests -v`
- [ ] Record a video no longer than five minutes using `VIDEO_SCRIPT.md`
- [ ] Add the GitHub and video links to the hackathon form
- [ ] Confirm `.env`, API keys, credentials, and real incident data are absent

## Recommended judging path

Use deterministic mode for the reproducible score and case 12 for the live demo. LLM mode is optional and requires separately funded API credits.

