---
title: RIG App Studio — QRSQPI Qualification Phase: 50 Questions
tags:
  - "RIG Architecture"
  - "Software Development"
  - "AI Infrastructure"
  - "Strategic Thinking"
  - "imports/markdown-2026-05-11-001"
createdAt: Mon May 11 2026 11:35:30 GMT-0600 (Mountain Daylight Time)
updatedAt: Mon May 11 2026 12:51:25 GMT-0600 (Mountain Daylight Time)
---



## Purpose


The Qualification phase determines whether an app should be built, what problem it solves, what risks exist, what success means, and what information is missing before moving into the rest of QRSQPI:



```text
Q: Qualification
R: Research / Requirements / Risk
S: Spec / System Design
Q: Quality / Quantified Evaluation
P: Production Plan
I: Implementation / Iteration / Inspection
```



The goal of Qualification is not to slow down building. It is to prevent RIG from building the wrong app quickly.




## 50 Qualification Questions



### 1. Business purpose


1. **What business problem are we solving?**
2. **Why does this problem matter now?**
3. **What happens if we do nothing?**
4. **What measurable outcome should improve after this app exists?**
5. **Is this app meant to save time, reduce errors, increase revenue, improve visibility, reduce risk, or improve customer/user experience?**
6. **What current process, spreadsheet, system, or manual workflow is this replacing or improving?**
7. **Who requested this app, and who actually benefits from it?**
8. **Who owns the business result after launch?**
9. **What would make this app a failure even if the software technically works?**
10. **What decision or action should become easier because of this app?**



### 2. Users and stakeholders


11. **Who are the primary users?**
12. **Who are the secondary users?**
13. **Who are the admin, manager, reviewer, or approver users?**
14. **Who is affected by the app but may never directly use it?**
15. **Who needs to approve the app before it goes live?**
16. **What does each user role need to accomplish in one session?**
17. **What does each user already know before opening the app?**
18. **What does each user need the app to explain, guide, or simplify?**
19. **Which users are technical, semi-technical, or non-technical?**
20. **What user behavior would indicate the app is confusing or failing?**



### 3. Workflow and process


21. **What is the current workflow from start to finish?**
22. **What should the future workflow look like after the app is built?**
23. **What steps should be automated?**
24. **What steps should remain human-controlled?**
25. **Where do users currently get stuck, delayed, or blocked?**
26. **What exceptions happen in the real world that the app must handle?**
27. **What edge cases happen rarely but would be costly if missed?**
28. **What approvals, reviews, or handoffs are required?**
29. **What notifications, reminders, or escalations are needed?**
30. **What should happen when someone rejects, cancels, edits, or reverses a workflow step?**



### 4. Data and integrations


31. **What data does the app need to read?**
32. **What data does the app need to create, update, or delete?**
33. **What system is the source of truth for each major data object?**
34. **What data is sensitive, confidential, regulated, financial, personal, or operationally critical?**
35. **Which users can view, edit, approve, export, or delete each type of data?**
36. **What databases, APIs, SaaS tools, spreadsheets, or internal systems must this app connect to?**
37. **What integrations are required for version one, and which can wait?**
38. **What should happen if an integration fails, times out, or returns bad data?**
39. **What data must be validated before it is saved or submitted?**
40. **What data must be logged for audit, compliance, troubleshooting, or accountability?**



### 5. Risk, governance, and AI boundaries


41. **What is the risk level of this app: low-risk prototype, internal MVP, production app, or mission-critical system?**
42. **What could go wrong if the app gives the wrong user access to the wrong data?**
43. **What could go wrong if the app makes, recommends, or automates the wrong decision?**
44. **What should AI be allowed to generate, suggest, summarize, or automate inside this app?**
45. **What should AI be forbidden from doing?**
46. **What AI actions require human approval before execution?**
47. **What data should never be sent to an AI model?**
48. **What security, compliance, legal, or policy requirements apply?**
49. **Who must review and approve the app before production release?**
50. **Who will maintain, monitor, and improve this app after launch?**



## Qualification phase output


After these 50 questions are answered, RIG should produce:



```text
App Qualification Brief
Business Outcome Statement
Stakeholder Map
User Role Map
Current Workflow Summary
Future Workflow Hypothesis
Data and Integration Inventory
Risk Classification
AI Boundary Policy
Missing Information List
Build / Don’t Build Recommendation
Recommended QRSQPI Plan
```




## Product implementation notes


These questions should become a reusable **QRSQPI Qualification template** inside RIG App Studio.



Recommended product objects:



```yaml
Question:
  project_id:
  phase: Qualification
  category:
  question:
  answer:
  confidence:
  source:
  required:
  blocking:
```



Recommended UI flow:



```text
New Project
→ App Studio
→ Describe App Intent
→ Generate Qualification Questions
→ Answer Critical Questions
→ Produce App Qualification Brief
→ Approve / Reject / Needs Research
```



Recommended gates:



```text
Gate 1: Qualification questions generated
Gate 2: Critical questions answered
Gate 3: Missing information identified
Gate 4: Risk level assigned
Gate 5: App owner assigned
Gate 6: Build / Don’t Build recommendation approved
```



This gives RIG App Studio a disciplined front door before AI generation begins.



