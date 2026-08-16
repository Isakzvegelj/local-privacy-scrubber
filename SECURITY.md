# Security policy

## Scope

This project is a local privacy-preprocessing tool. It is not a guarantee that
all sensitive information will be detected or removed. Do not use the output
without human review.

## Reporting a vulnerability

Please do not open a public issue containing private documents, credentials,
model cache data, or an exploitable security detail. Contact the repository
maintainer privately through the contact method listed on the GitHub profile.
Include a minimal synthetic reproduction, affected version/commit, operating
system, and expected versus actual behavior. Never send the original
confidential document.

## Safe contributions

- Use synthetic fixtures only.
- Do not commit PDFs, personal data, scrubbed output, manifests containing
  sensitive information, credentials, or model files.
- Add a regression test for detection or output-handling bugs where possible.
- Review dependency and model license terms before redistribution.
