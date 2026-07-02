# Requirements Gap Analysis Report

Generated at: `2026-07-02T04:59:51.864647+00:00`
Model: `gpt-4.1-mini`
Deterministic fallback used: `True`

## Summary

- Requirements extracted: 32
- Engineering decisions extracted: 18
- Gaps identified: 10
- Warnings: 0
- Errors: 9

## Gaps

### GAP-001: scope_mismatch

- Confidence: high
- Requirement refs: REQ-003
- Solution refs: SOL-002, SOL-003, SOL-006
- Description: Ticket routing is addressed, but the different SLA obligations are not represented in the engineering plan.
- Suggested action: Add SLA policy fields, timers, escalation rules, and tests for billing, technical, and general tiers.
- Reasoning: Engineering discussed routing mechanics but no SLA enforcement.

### GAP-002: scope_mismatch

- Confidence: high
- Requirement refs: REQ-008
- Solution refs: SOL-003, SOL-006, SOL-007
- Description: Business asked for at least 24 months of history, but engineering only committed to a 12-month default with older records behind load-more.
- Suggested action: Confirm whether load-more satisfies the 24-month requirement and define acceptance criteria for history range and filters.
- Reasoning: The requirement and solution mention different history ranges.

### GAP-003: unaddressed_requirement

- Confidence: high
- Requirement refs: REQ-010
- Solution refs: None
- Description: GDPR compliance is required for EU operations but no privacy, retention, export, or deletion implementation was discussed.
- Suggested action: Add GDPR-specific implementation decisions and compliance acceptance criteria.
- Reasoning: The business transcript names GDPR; engineering decisions do not.

### GAP-004: unaddressed_requirement

- Confidence: high
- Requirement refs: REQ-013
- Solution refs: SOL-001, SOL-006, SOL-015
- Description: Admin impersonation was requested but is missing from the engineering plan.
- Suggested action: Design audited impersonation with permission checks and support-session logging.
- Reasoning: Auth is planned, but impersonation is not.

### GAP-005: scope_mismatch

- Confidence: high
- Requirement refs: REQ-015
- Solution refs: SOL-009, SOL-010, SOL-011, SOL-018
- Description: Refund approval is required for launch but engineering deferred it.
- Suggested action: Move approval workflow into launch scope or get explicit business sign-off.
- Reasoning: Engineering deferred a must-have workflow.

### GAP-006: unaddressed_requirement

- Confidence: high
- Requirement refs: REQ-017
- Solution refs: SOL-008, SOL-009, SOL-010
- Description: PCI compliance is a business constraint but is not called out in the payment implementation plan.
- Suggested action: Document card-data boundaries, tokenization, audit responsibilities, and PCI validation scope.
- Reasoning: Payment technology is mentioned without compliance controls.

### GAP-007: unaddressed_requirement

- Confidence: high
- Requirement refs: REQ-022
- Solution refs: None
- Description: HIPAA/privacy requirements are not addressed in the appointment implementation plan.
- Suggested action: Specify PHI handling, access controls, logging, retention, and vendor constraints.
- Reasoning: The business transcript names HIPAA; engineering decisions do not.

### GAP-008: scope_mismatch

- Confidence: medium
- Requirement refs: REQ-026
- Solution refs: SOL-004, SOL-011, SOL-014
- Description: The reminder channel requested by business includes SMS or phone, while engineering only planned email reminders.
- Suggested action: Confirm accepted reminder channels and add SMS/phone support if required.
- Reasoning: Engineering chose a narrower notification channel.

### GAP-009: scope_mismatch

- Confidence: high
- Requirement refs: REQ-028
- Solution refs: SOL-016, SOL-017
- Description: Business asked for real-time stock visibility, but engineering proposed delayed synchronization.
- Suggested action: Define freshness SLA and implement event-driven or streaming updates if real-time is required.
- Reasoning: The stated update frequencies conflict.

### GAP-010: implicit_assumption

- Confidence: medium
- Requirement refs: REQ-002
- Solution refs: SOL-002
- Description: Keyword-based routing assumes ticket body text is sufficient to choose the correct support tier.
- Suggested action: Validate routing accuracy expectations and add fallback/manual triage rules.
- Reasoning: Engineering introduced an implementation assumption not confirmed by business.

## Requirements

### REQ-001

- Source: BT-001.txt
- Priority: must_have
- Statement: They need their enterprise users to be able to log in, see their account history, and raise support tickets
- Constraints: None
- Speaker or role: Sarah (PM)
- Evidence: Sarah (PM): Okay, so the core ask from the client is a customer portal. They need their enterprise users to be able to log in, see their account history, and raise support tickets.
- Ambiguity notes: None

### REQ-002

- Source: BT-001.txt
- Priority: must_have
- Statement: And the support tickets need to route to the right team automatically
- Constraints: None
- Speaker or role: James (Client)
- Evidence: James (Client): Right, and the support tickets need to route to the right team automatically. We have three tiers - billing, technical, and general - and each has a different SLA.
- Ambiguity notes: Routing criteria are not fully specified.

### REQ-003

- Source: BT-001.txt
- Priority: must_have
- Statement: And each has a different SLA
- Constraints: SLA
- Speaker or role: James (Client)
- Evidence: James (Client): Right, and the support tickets need to route to the right team automatically. We have three tiers - billing, technical, and general - and each has a different SLA.
- Ambiguity notes: Exact SLA durations are not specified.

### REQ-004

- Source: BT-001.txt
- Priority: must_have
- Statement: What about notifications? Do users need to be kept in the loop on ticket status?
- Constraints: None
- Speaker or role: Sarah (PM)
- Evidence: Sarah (PM): Got it. What about notifications? Do users need to be kept in the loop on ticket status?
- Ambiguity notes: None

### REQ-005

- Source: BT-001.txt
- Priority: must_have
- Statement: Email at minimum
- Constraints: email notification
- Speaker or role: James (Client)
- Evidence: James (Client): Absolutely. Email at minimum. We talked about SMS but that's a nice-to-have. The main thing is they shouldn't have to log back in just to check status.
- Ambiguity notes: None

### REQ-006

- Source: BT-001.txt
- Priority: nice_to_have
- Statement: We talked about SMS but that's a nice-to-have
- Constraints: SMS notification
- Speaker or role: James (Client)
- Evidence: James (Client): Absolutely. Email at minimum. We talked about SMS but that's a nice-to-have. The main thing is they shouldn't have to log back in just to check status.
- Ambiguity notes: None

### REQ-007

- Source: BT-001.txt
- Priority: should_have
- Statement: The main thing is they shouldn't have to log back in just to check status
- Constraints: None
- Speaker or role: James (Client)
- Evidence: James (Client): Absolutely. Email at minimum. We talked about SMS but that's a nice-to-have. The main thing is they shouldn't have to log back in just to check status.
- Ambiguity notes: None

### REQ-008

- Source: BT-001.txt
- Priority: must_have
- Statement: At least 24 months
- Constraints: 24 months history
- Speaker or role: James (Client)
- Evidence: James (Client): At least 24 months. Ideally filterable by date and type. Oh - and it has to be GDPR compliant. We're operating in the EU.
- Ambiguity notes: None

### REQ-009

- Source: BT-001.txt
- Priority: nice_to_have
- Statement: Ideally filterable by date and type
- Constraints: None
- Speaker or role: James (Client)
- Evidence: James (Client): At least 24 months. Ideally filterable by date and type. Oh - and it has to be GDPR compliant. We're operating in the EU.
- Ambiguity notes: Business phrased this as an ideal outcome, so priority may need confirmation.

### REQ-010

- Source: BT-001.txt
- Priority: must_have
- Statement: And it has to be GDPR compliant
- Constraints: GDPR compliance
- Speaker or role: James (Client)
- Evidence: James (Client): At least 24 months. Ideally filterable by date and type. Oh - and it has to be GDPR compliant. We're operating in the EU.
- Ambiguity notes: None

### REQ-011

- Source: BT-001.txt
- Priority: must_have
- Statement: What about access control? Is this just end users or do admins need a separate view?
- Constraints: admin access
- Speaker or role: Sarah (PM)
- Evidence: Sarah (PM): Understood. What about access control? Is this just end users or do admins need a separate view?
- Ambiguity notes: None

### REQ-012

- Source: BT-001.txt
- Priority: must_have
- Statement: Admins need to see everything across all accounts, not just their own
- Constraints: admin access
- Speaker or role: James (Client)
- Evidence: James (Client): Admins need to see everything across all accounts, not just their own. And they should be able to impersonate a user for support purposes.
- Ambiguity notes: None

### REQ-013

- Source: BT-001.txt
- Priority: should_have
- Statement: And they should be able to impersonate a user for support purposes
- Constraints: None
- Speaker or role: James (Client)
- Evidence: James (Client): Admins need to see everything across all accounts, not just their own. And they should be able to impersonate a user for support purposes.
- Ambiguity notes: None

### REQ-014

- Source: BT-002.txt
- Priority: must_have
- Statement: The finance team needs a payments portal where customers can see invoices, pay open balances, and request refunds
- Constraints: None
- Speaker or role: Maya (Product Lead)
- Evidence: Maya (Product Lead): The finance team needs a payments portal where customers can see invoices, pay open balances, and request refunds.
- Ambiguity notes: None

### REQ-015

- Source: BT-002.txt
- Priority: must_have
- Statement: Refunds over 500 dollars must require manager approval before money is returned
- Constraints: approval workflow
- Speaker or role: Luis (Finance Ops)
- Evidence: Luis (Finance Ops): Refunds over 500 dollars must require manager approval before money is returned. Smaller refunds should still keep a reason code.
- Ambiguity notes: None

### REQ-016

- Source: BT-002.txt
- Priority: should_have
- Statement: Smaller refunds should still keep a reason code
- Constraints: None
- Speaker or role: Luis (Finance Ops)
- Evidence: Luis (Finance Ops): Refunds over 500 dollars must require manager approval before money is returned. Smaller refunds should still keep a reason code.
- Ambiguity notes: None

### REQ-017

- Source: BT-002.txt
- Priority: must_have
- Statement: We also need PCI compliance
- Constraints: PCI compliance
- Speaker or role: Maya (Product Lead)
- Evidence: Maya (Product Lead): We also need PCI compliance. We should not store raw card numbers, and the client wants the compliance boundary documented.
- Ambiguity notes: None

### REQ-018

- Source: BT-002.txt
- Priority: should_have
- Statement: We should not store raw card numbers, and the client wants the compliance boundary documented
- Constraints: None
- Speaker or role: Maya (Product Lead)
- Evidence: Maya (Product Lead): We also need PCI compliance. We should not store raw card numbers, and the client wants the compliance boundary documented.
- Ambiguity notes: None

### REQ-019

- Source: BT-002.txt
- Priority: must_have
- Statement: Customers need email updates when a refund is approved, rejected, or paid out
- Constraints: email notification
- Speaker or role: Luis (Finance Ops)
- Evidence: Luis (Finance Ops): Customers need email updates when a refund is approved, rejected, or paid out.
- Ambiguity notes: None

### REQ-020

- Source: BT-002.txt
- Priority: must_have
- Statement: Support admins need to search refunds by invoice number and customer account
- Constraints: admin access
- Speaker or role: Maya (Product Lead)
- Evidence: Maya (Product Lead): Support admins need to search refunds by invoice number and customer account.
- Ambiguity notes: None

### REQ-021

- Source: BT-003.txt
- Priority: must_have
- Statement: Patients need to book, cancel, and reschedule appointments without calling the front desk
- Constraints: None
- Speaker or role: Rina (Clinic Ops)
- Evidence: Rina (Clinic Ops): Patients need to book, cancel, and reschedule appointments without calling the front desk.
- Ambiguity notes: None

### REQ-022

- Source: BT-003.txt
- Priority: must_have
- Statement: This has to be HIPAA compliant
- Constraints: HIPAA/privacy compliance
- Speaker or role: Dr. Chen (Medical Director)
- Evidence: Dr. Chen (Medical Director): This has to be HIPAA compliant. Appointment notes and patient identifiers must stay private.
- Ambiguity notes: None

### REQ-023

- Source: BT-003.txt
- Priority: must_have
- Statement: Appointment notes and patient identifiers must stay private
- Constraints: None
- Speaker or role: Dr. Chen (Medical Director)
- Evidence: Dr. Chen (Medical Director): This has to be HIPAA compliant. Appointment notes and patient identifiers must stay private.
- Ambiguity notes: None

### REQ-024

- Source: BT-003.txt
- Priority: should_have
- Statement: Providers should only see appointments for their own patients unless they are covering for another provider
- Constraints: None
- Speaker or role: Rina (Clinic Ops)
- Evidence: Rina (Clinic Ops): Providers should only see appointments for their own patients unless they are covering for another provider.
- Ambiguity notes: None

### REQ-025

- Source: BT-003.txt
- Priority: unknown
- Statement: Reminder messages are important
- Constraints: None
- Speaker or role: Dr. Chen (Medical Director)
- Evidence: Dr. Chen (Medical Director): Reminder messages are important. We need SMS reminders 24 hours and 2 hours before the visit, and reminders must not include diagnosis details.
- Ambiguity notes: None

### REQ-026

- Source: BT-003.txt
- Priority: must_have
- Statement: We need SMS reminders 24 hours and 2 hours before the visit, and reminders must not include diagnosis details
- Constraints: SMS notification
- Speaker or role: Dr. Chen (Medical Director)
- Evidence: Dr. Chen (Medical Director): Reminder messages are important. We need SMS reminders 24 hours and 2 hours before the visit, and reminders must not include diagnosis details.
- Ambiguity notes: None

### REQ-027

- Source: BT-003.txt
- Priority: must_have
- Statement: The front desk needs a same-day calendar view for all providers
- Constraints: None
- Speaker or role: Rina (Clinic Ops)
- Evidence: Rina (Clinic Ops): The front desk needs a same-day calendar view for all providers.
- Ambiguity notes: None

### REQ-028

- Source: BT-004.txt
- Priority: must_have
- Statement: Store managers need a real-time dashboard for stock levels across every warehouse
- Constraints: real-time updates
- Speaker or role: Owen (Warehouse Lead)
- Evidence: Owen (Warehouse Lead): Store managers need a real-time dashboard for stock levels across every warehouse.
- Ambiguity notes: None

### REQ-029

- Source: BT-004.txt
- Priority: should_have
- Statement: Buyers should see low-stock alerts and reorder suggestions, but they should not be able to adjust quantities
- Constraints: None
- Speaker or role: Priya (Operations)
- Evidence: Priya (Operations): Buyers should see low-stock alerts and reorder suggestions, but they should not be able to adjust quantities.
- Ambiguity notes: None

### REQ-030

- Source: BT-004.txt
- Priority: must_have
- Statement: Warehouse supervisors need permission to adjust stock after cycle counts
- Constraints: None
- Speaker or role: Owen (Warehouse Lead)
- Evidence: Owen (Warehouse Lead): Warehouse supervisors need permission to adjust stock after cycle counts.
- Ambiguity notes: None

### REQ-031

- Source: BT-004.txt
- Priority: must_have
- Statement: Every manual quantity change must have audit logging with who changed it, the old value, the new value, and the reason
- Constraints: audit logging
- Speaker or role: Priya (Operations)
- Evidence: Priya (Operations): Every manual quantity change must have audit logging with who changed it, the old value, the new value, and the reason.
- Ambiguity notes: None

### REQ-032

- Source: BT-004.txt
- Priority: must_have
- Statement: We also need exportable reports by location and product category
- Constraints: None
- Speaker or role: Owen (Warehouse Lead)
- Evidence: Owen (Warehouse Lead): We also need exportable reports by location and product category.
- Ambiguity notes: None

## Engineering Decisions

### SOL-001

- Source: ET-001.txt
- Area: authentication and access control
- Decision: So for the portal, I'm thinking Next.js on the front end, FastAPI backend. Auth via Auth0.
- Technology choices: Next.js, FastAPI, Auth0
- Scope limitations: None
- Deferred or de-scoped items: None
- Assumptions: None
- Evidence: Dev (Amir): So for the portal, I'm thinking Next.js on the front end, FastAPI backend. Auth via Auth0.

### SOL-002

- Source: ET-001.txt
- Area: support tickets
- Decision: Makes sense. For the ticket system, we could use a simple state machine - open, in-progress, resolved. Routing can be a rules engine based on keywords in the ticket body.
- Technology choices: None
- Scope limitations: None
- Deferred or de-scoped items: None
- Assumptions: Assumes keyword matching is sufficient for ticket routing.
- Evidence: Dev (Priya): Makes sense. For the ticket system, we could use a simple state machine - open, in-progress, resolved. Routing can be a rules engine based on keywords in the ticket body.

### SOL-003

- Source: ET-001.txt
- Area: support tickets
- Decision: Yeah. I was thinking we store tickets in Postgres, account history in the same DB. Should be fine for the scale they're talking about.
- Technology choices: Postgres
- Scope limitations: None
- Deferred or de-scoped items: None
- Assumptions: Assumes the selected data store handles expected scale.
- Evidence: Dev (Amir): Yeah. I was thinking we store tickets in Postgres, account history in the same DB. Should be fine for the scale they're talking about.

### SOL-004

- Source: ET-001.txt
- Area: notifications
- Decision: What about notifications? I can hook up SendGrid for email pretty quickly.
- Technology choices: SendGrid
- Scope limitations: None
- Deferred or de-scoped items: None
- Assumptions: None
- Evidence: Dev (Priya): What about notifications? I can hook up SendGrid for email pretty quickly.

### SOL-005

- Source: ET-001.txt
- Area: notifications
- Decision: Let's do that. We'll skip SMS for now unless they push for it.
- Technology choices: None
- Scope limitations: Decision is explicitly limited for the initial scope.
- Deferred or de-scoped items: SMS notifications
- Assumptions: Assumes deferred scope is acceptable to the business.
- Evidence: Dev (Amir): Let's do that. We'll skip SMS for now unless they push for it.

### SOL-006

- Source: ET-001.txt
- Area: authentication and access control
- Decision: Agreed. I'll start on the ticket UI. You take auth and account history?
- Technology choices: None
- Scope limitations: None
- Deferred or de-scoped items: None
- Assumptions: None
- Evidence: Dev (Priya): Agreed. I'll start on the ticket UI. You take auth and account history?

### SOL-007

- Source: ET-001.txt
- Area: account history
- Decision: Sure. History page will show the last 12 months by default with a load-more for older records.
- Technology choices: None
- Scope limitations: History defaults to 12 months.
- Deferred or de-scoped items: None
- Assumptions: Assumes default view behavior satisfies the business need.
- Evidence: Dev (Amir): Sure. History page will show the last 12 months by default with a load-more for older records.

### SOL-008

- Source: ET-002.txt
- Area: payments
- Decision: For payments, let's use Stripe Checkout and Stripe webhooks. We won't touch raw card data.
- Technology choices: Stripe
- Scope limitations: None
- Deferred or de-scoped items: None
- Assumptions: None
- Evidence: Dev (Nora): For payments, let's use Stripe Checkout and Stripe webhooks. We won't touch raw card data.

### SOL-009

- Source: ET-002.txt
- Area: refunds
- Decision: The refund path can call the Stripe refunds API directly from the support console. That gets us moving quickly.
- Technology choices: Stripe
- Scope limitations: None
- Deferred or de-scoped items: None
- Assumptions: None
- Evidence: Dev (Eli): The refund path can call the Stripe refunds API directly from the support console. That gets us moving quickly.

### SOL-010

- Source: ET-002.txt
- Area: refunds
- Decision: Manual approval can come later. For MVP, support agents will issue refunds and finance can review the Stripe dashboard.
- Technology choices: Stripe
- Scope limitations: None
- Deferred or de-scoped items: None
- Assumptions: Assumes deferred scope is acceptable to the business.
- Evidence: Dev (Nora): Manual approval can come later. For MVP, support agents will issue refunds and finance can review the Stripe dashboard.

### SOL-011

- Source: ET-002.txt
- Area: notifications
- Decision: We can store refund reason codes in Postgres and send status emails with SendGrid.
- Technology choices: Postgres, SendGrid
- Scope limitations: None
- Deferred or de-scoped items: None
- Assumptions: None
- Evidence: Dev (Eli): We can store refund reason codes in Postgres and send status emails with SendGrid.

### SOL-012

- Source: ET-003.txt
- Area: appointment booking
- Decision: We can build the booking UI in React and use FastAPI for appointments.
- Technology choices: FastAPI, React
- Scope limitations: None
- Deferred or de-scoped items: None
- Assumptions: None
- Evidence: Dev (Sam): We can build the booking UI in React and use FastAPI for appointments.

### SOL-013

- Source: ET-003.txt
- Area: appointment booking
- Decision: Let's store appointments in Postgres with patient ID, provider ID, time, and status.
- Technology choices: Postgres
- Scope limitations: None
- Deferred or de-scoped items: None
- Assumptions: None
- Evidence: Dev (Isha): Let's store appointments in Postgres with patient ID, provider ID, time, and status.

### SOL-014

- Source: ET-003.txt
- Area: notifications
- Decision: For reminders, SendGrid email only is simplest. SMS can be a later add-on if the clinic asks again.
- Technology choices: SendGrid
- Scope limitations: Reminder implementation is email-only.
- Deferred or de-scoped items: None
- Assumptions: Assumes deferred scope is acceptable to the business.
- Evidence: Dev (Sam): For reminders, SendGrid email only is simplest. SMS can be a later add-on if the clinic asks again.

### SOL-015

- Source: ET-003.txt
- Area: authentication and access control
- Decision: Provider access can use the same authenticated user table we already have.
- Technology choices: None
- Scope limitations: None
- Deferred or de-scoped items: None
- Assumptions: None
- Evidence: Dev (Sam): Provider access can use the same authenticated user table we already have.

### SOL-016

- Source: ET-004.txt
- Area: general implementation
- Decision: The dashboard can read from the warehouse database through a nightly ETL into Postgres.
- Technology choices: Postgres
- Scope limitations: Updates are nightly rather than real-time.
- Deferred or de-scoped items: None
- Assumptions: None
- Evidence: Dev (Jon): The dashboard can read from the warehouse database through a nightly ETL into Postgres.

### SOL-017

- Source: ET-004.txt
- Area: inventory
- Decision: For permissions, let's keep one operations role for launch so everyone can view and adjust inventory.
- Technology choices: None
- Scope limitations: None
- Deferred or de-scoped items: None
- Assumptions: None
- Evidence: Dev (Jon): For permissions, let's keep one operations role for launch so everyone can view and adjust inventory.

### SOL-018

- Source: ET-004.txt
- Area: audit logging
- Decision: Audit logging is important, but we can defer audit later and rely on database backups for now.
- Technology choices: None
- Scope limitations: Decision is explicitly limited for the initial scope.
- Deferred or de-scoped items: Audit logging
- Assumptions: Assumes deferred scope is acceptable to the business.
- Evidence: Dev (Leah): Audit logging is important, but we can defer audit later and rely on database backups for now.

## Structured Errors

- requirements_agent: BT-001.txt: OPENAI_API_KEY is not set.
- requirements_agent: BT-002.txt: OPENAI_API_KEY is not set.
- requirements_agent: BT-003.txt: OPENAI_API_KEY is not set.
- requirements_agent: BT-004.txt: OPENAI_API_KEY is not set.
- solution_agent: ET-001.txt: OPENAI_API_KEY is not set.
- solution_agent: ET-002.txt: OPENAI_API_KEY is not set.
- solution_agent: ET-003.txt: OPENAI_API_KEY is not set.
- solution_agent: ET-004.txt: OPENAI_API_KEY is not set.
- gap_analysis_agent: OPENAI_API_KEY is not set.
