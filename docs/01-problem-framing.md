# Stage 1: Problem framing

## Evidence labels

**Given** comes from the challenge brief. **Researched** has a source.
**Assumption** is a condition we chose. **Hypothesis** needs validation.
We have no researched evidence yet.

## Context

| Statement | Label |
|---|---|
| A fictional organisation serves individual customers | Given |
| Onboarding may begin online or with an employee | Given |
| Documents may be provided and reviewed; customers get an outcome or a further request | Given |
| The organisation is a retail bank opening accounts | Assumption |

## Candidates

| | 1. Document correction loop (selected) | 2. Lost context between assisted and digital | 3. Fragmented channels and legacy checks |
|---|---|---|---|
| Problem | Mismatches are found and explained by hand | Notes do not carry over when channels change | Systems are disconnected |
| Who | Reviewers, applicants | Applicants, employees | Reviewers, agents, engineers, applicants |
| Why it may matter (hypothesis) | Repeat requests and delay | Repeated information and restarts | Duplicate requests and unclear status |
| Support | Given journey includes review and further requests; frequency not shown | Given journey has two channels; loss not shown | Given journey may involve several systems; fragmentation not shown |
| Assumed | Form, identity and address proof compared by hand | Employees take notes | Several systems; legacy checks simulated |
| Unknown | Frequency, rounds, time | Switching rate, what is lost | Real landscape and failure points |

## Selected problem (hypothesis)

When a bank applicant's submitted documents do not match their application details,
onboarding reviewers must spot each issue manually and explain it to the applicant.
Missed or unclear issues lead to repeated requests, longer turnaround and applicants
who do not know what to do next.

### Why selected

- Two clear users and a visible before and after.
- AI has a limited, useful role while important rules stay deterministic.
- Testable with planted issues that have known answers.
- Document checking is a common idea, so we focus on the whole resolution loop.

## Success targets (assumptions, not results)

| Measure | Target |
|---|---|
| Planted issues detected | At least 90% |
| False alarms on clean or harmless cases | 10% or fewer |
| Comparison findings linked to source text | 100% |
| Approvals or rejections by AI | Zero |
| Injected instructions changing an outcome | Zero |
| Correction rounds | Fewer than a one-issue-at-a-time baseline (not yet measured) |
| Request clarity | Someone outside the team can say what to fix (not yet tested) |

## Parked problems and next steps

- **Candidate 2:** the AI role is narrow, and a shared form might solve it. Interview staff, compare options, then prototype customer-confirmed notes.
- **Candidate 3:** broad and hard to show with mocks. Map one journey, find the most frequent break, test a shared status against simulated checks.

## Open questions

How common are mismatches? How many correction rounds happen? Are unclear requests a
cause of repeats? Will reviewers check suggestions or accept them blindly? Is name and
address classification reliable and fair?
