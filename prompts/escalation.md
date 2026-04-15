# Escalation Prompt Templates

When the agent is stuck and needs to reach out via Slack, Gmail, or Teams, use these structured templates.

---

## Slack Escalation

### Message Format
```
:rotating_light: *[Project Name] — Input Needed*

*Phase*: [Current Phase]
*Task*: [TASK-xxx: Title]
*Urgency*: [Low / Medium / High / Critical]

*Context*:
[1-2 sentences about what we're doing]

*Blocker*:
[What specifically is blocking progress]

*What I've Tried*:
- [Approach 1 — why it didn't work]
- [Approach 2 — why it didn't work]

*Options*:
1. [Option A] — [pros/cons in one line]
2. [Option B] — [pros/cons in one line]

*Decision Needed By*: [date/time if deadline exists]
cc: [relevant people]
```

---

## Gmail Escalation

### Subject Line
`[Project Name] — Input Needed: [Short Description] [Urgency: High/Medium/Low]`

### Body
```
Hi [Name],

I'm working on [Project Name] and need your input on a decision in Phase [X].

CURRENT STATE
[Brief description of where we are]

BLOCKER
[What's blocking us]

OPTIONS
1. [Option A]
   - Pros: [...]
   - Cons: [...]
   
2. [Option B]
   - Pros: [...]
   - Cons: [...]

MY RECOMMENDATION
[If in Passenger mode, include recommendation. If Driver mode, omit.]

Could you please advise? [If deadline:] We need a decision by [date] to stay on track.

Thanks,
[Project Autopilot on behalf of User]
```

---

## Teams Escalation

### Webhook Payload
```json
{
  "@type": "MessageCard",
  "themeColor": "FF0000",
  "summary": "[Project Name] — Input Needed",
  "sections": [{
    "activityTitle": "[Project Name] — Input Needed",
    "activitySubtitle": "Phase [X] | Task [TASK-xxx]",
    "facts": [
      { "name": "Urgency", "value": "[Level]" },
      { "name": "Blocker", "value": "[Description]" },
      { "name": "Decision Needed By", "value": "[Date]" }
    ],
    "text": "[Full context with options]"
  }]
}
```

---

## Escalation Decision Tree

```
Is the agent stuck?
├── No → Continue working
└── Yes → Can you resolve with available context?
    ├── Yes → Resolve and document
    └── No → Is the user actively in conversation?
        ├── Yes → Ask in conversation (always try first)
        └── No → What integrations are configured?
            ├── Slack → Post to configured channel
            ├── Gmail → Send email to configured recipients
            ├── Teams → Post to configured webhook
            └── None → Wait and retry in conversation
```

## Escalation Urgency Levels

| Level | When | Response Expected |
|-------|------|-------------------|
| **Low** | Nice-to-have input, won't block progress | Within 2-3 days |
| **Medium** | Will block progress within 1-2 days | Within 1 day |
| **High** | Currently blocking progress | Within hours |
| **Critical** | Production issue or deadline at risk | Immediate |
