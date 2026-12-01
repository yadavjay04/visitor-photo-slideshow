# TEST_PLAN.md

Run these checks manually and record results (Pass/Fail and notes).

| ID | Test | Expected |
|---|---|---|
| T01 | Open `/` | Upload page loads |
| T02 | Upload valid JPG | Accepted |
| T03 | Upload valid PNG | Accepted |
| T04 | Upload valid WEBP | Accepted |
| T05 | Upload unsupported extension | Rejected |
| T06 | Upload fake/non-image file | Rejected |
| T07 | Upload image above 5 MB | Rejected |
| T08 | Upload more than 10 photos | Rejected |
| T09 | Upload without consent | Rejected |
| T10 | Upload multiple photos | Saved |
| T11 | Open `/display` | Slideshow starts |
| T12 | Upload while display open | Display eventually updates |
| T13 | Open `/my-photos` same browser | Visitor photos visible |
| T14 | Use a different browser | No visitor photos for its token |
| T15 | Remove photo | Photo removed |
| T16 | Try duplicate original filenames | Files remain distinct |
